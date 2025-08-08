"""
Data ingestion module for fetching SEC filings
"""
import requests
import json
import time
from datetime import datetime, timedelta
from pathlib import Path
from typing import List, Dict, Optional, Any
from loguru import logger
import sqlite3
from bs4 import BeautifulSoup
import re
from sec_api import QueryApi, ExtractorApi

from config import settings


class SECDataIngestion:
    """Handles fetching and storing SEC filings using the official SEC API"""
    
    def __init__(self):
        self.query_api = QueryApi(api_key=settings.sec_api_key)
        self.extractor_api = ExtractorApi(api_key=settings.sec_api_key)
        self._setup_directories()
        self._setup_database()
    
    def _setup_directories(self):
        """Create necessary directories"""
        settings.data_dir.mkdir(exist_ok=True)
        settings.filings_dir.mkdir(exist_ok=True)
        settings.chunks_dir.mkdir(exist_ok=True)
        settings.vector_db_path.mkdir(exist_ok=True)
    
    def _setup_database(self):
        """Initialize SQLite database for metadata"""
        conn = sqlite3.connect(settings.sqlite_db_path)
        cursor = conn.cursor()
        
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS filings (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                ticker TEXT NOT NULL,
                filing_type TEXT NOT NULL,
                filing_date TEXT NOT NULL,
                accession_number TEXT UNIQUE,
                company_name TEXT,
                file_path TEXT,
                sections TEXT,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        ''')
        
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS chunks (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                filing_id INTEGER,
                section_name TEXT,
                chunk_text TEXT,
                chunk_index INTEGER,
                file_path TEXT,
                FOREIGN KEY (filing_id) REFERENCES filings (id)
            )
        ''')
        
        conn.commit()
        conn.close()
    
    def fetch_filings(self, ticker: str, filing_type: str, start_date: str, end_date: str) -> List[Dict]:
        """Fetch filings from SEC API using the official package"""
        try:
            # Build query string according to SEC API documentation
            query = f'ticker:{ticker} AND formType:"{filing_type}" AND filedAt:[{start_date} TO {end_date}]'
            
            search_params = {
                "query": query,
                "from": "0",
                "size": "100",
                "sort": [{"filedAt": {"order": "desc"}}],
            }
            
            response = self.query_api.get_filings(search_params)
            return response.get("filings", [])
            
        except Exception as e:
            logger.error(f"Error fetching filings for {ticker}: {e}")
            return []
    
    def fetch_filing_content(self, accession_number: str) -> Optional[str]:
        """Fetch the actual filing content using the Extractor API"""
        try:
            # Use the Extractor API to get filing content
            filing_text = self.extractor_api.get_filing(accession_number)
            return filing_text
            
        except Exception as e:
            logger.error(f"Error fetching filing content for {accession_number}: {e}")
            return None
    
    def parse_html_content(self, html_content: str) -> Dict[str, str]:
        """Parse HTML content and extract sections"""
        soup = BeautifulSoup(html_content, 'html.parser')
        sections = {}
        
        # Common SEC filing sections
        section_patterns = {
            "risk_factors": r"risk factors|item 1a\. risk factors",
            "business": r"item 1\. business|business description",
            "md_and_a": r"item 7\. management|md&a|management discussion",
            "financial_statements": r"item 8\. financial|financial statements",
            "executive_compensation": r"executive compensation|item 11",
            "related_party_transactions": r"related party|item 13",
            "legal_proceedings": r"legal proceedings|item 3",
            "market_risk": r"market risk|item 7a",
            "quantitative_qualitative": r"quantitative and qualitative|item 7a"
        }
        
        # Extract text content
        text_content = soup.get_text()
        
        # Find sections based on patterns
        for section_name, pattern in section_patterns.items():
            matches = re.finditer(pattern, text_content, re.IGNORECASE)
            for match in matches:
                start_pos = match.start()
                # Extract a reasonable chunk around the section
                end_pos = min(start_pos + 50000, len(text_content))
                sections[section_name] = text_content[start_pos:end_pos].strip()
        
        return sections
    
    def store_filing_metadata(self, filing_data: Dict, file_path: str) -> int:
        """Store filing metadata in database"""
        conn = sqlite3.connect(settings.sqlite_db_path)
        cursor = conn.cursor()
        
        cursor.execute('''
            INSERT OR REPLACE INTO filings 
            (ticker, filing_type, filing_date, accession_number, company_name, file_path, sections)
            VALUES (?, ?, ?, ?, ?, ?, ?)
        ''', (
            filing_data.get("ticker"),
            filing_data.get("formType"),
            filing_data.get("filedAt"),
            filing_data.get("accessionNo"),
            filing_data.get("companyName"),
            file_path,
            json.dumps(filing_data.get("sections", {}))
        ))
        
        filing_id = cursor.lastrowid
        conn.commit()
        conn.close()
        return filing_id
    
    def process_filings(self, days_back: int = 365):
        """Process filings for all configured companies"""
        end_date = datetime.now().strftime("%Y-%m-%d")
        start_date = (datetime.now() - timedelta(days=days_back)).strftime("%Y-%m-%d")
        
        for ticker in settings.companies:
            logger.info(f"Processing filings for {ticker}")
            
            for filing_type in settings.filing_types:
                filings = self.fetch_filings(ticker, filing_type, start_date, end_date)
                
                for filing in filings:
                    accession_number = filing.get("accessionNo")
                    if not accession_number:
                        continue
                    
                    # Check if already processed
                    conn = sqlite3.connect(settings.sqlite_db_path)
                    cursor = conn.cursor()
                    cursor.execute("SELECT id FROM filings WHERE accession_number = ?", (accession_number,))
                    if cursor.fetchone():
                        conn.close()
                        continue
                    conn.close()
                    
                    # Fetch filing content
                    content = self.fetch_filing_content(accession_number)
                    if not content:
                        continue
                    
                    # Parse sections
                    sections = self.parse_html_content(content)
                    
                    # Save filing
                    file_path = settings.filings_dir / f"{ticker}_{filing_type}_{accession_number}.html"
                    with open(file_path, 'w', encoding='utf-8') as f:
                        f.write(content)
                    
                    # Store metadata
                    filing_data = {
                        "ticker": ticker,
                        "formType": filing_type,
                        "filedAt": filing.get("filedAt"),
                        "accessionNo": accession_number,
                        "companyName": filing.get("companyName"),
                        "sections": sections
                    }
                    
                    filing_id = self.store_filing_metadata(filing_data, str(file_path))
                    logger.info(f"Stored filing {accession_number} for {ticker}")
                    
                    # Add delay to respect API limits
                    time.sleep(1)
    
    def get_filing_stats(self) -> Dict[str, Any]:
        """Get statistics about stored filings"""
        conn = sqlite3.connect(settings.sqlite_db_path)
        cursor = conn.cursor()
        
        cursor.execute("SELECT COUNT(*) FROM filings")
        total_filings = cursor.fetchone()[0]
        
        cursor.execute("SELECT COUNT(*) FROM chunks")
        total_chunks = cursor.fetchone()[0]
        
        cursor.execute("SELECT DISTINCT ticker FROM filings")
        companies = [row[0] for row in cursor.fetchall()]
        
        cursor.execute("SELECT DISTINCT filing_type FROM filings")
        filing_types = [row[0] for row in cursor.fetchall()]
        
        conn.close()
        
        return {
            "total_filings": total_filings,
            "total_chunks": total_chunks,
            "companies": companies,
            "filing_types": filing_types
        }


if __name__ == "__main__":
    ingestion = SECDataIngestion()
    ingestion.process_filings()
    stats = ingestion.get_filing_stats()
    print(f"Processing complete. Stats: {stats}") 