#!/usr/bin/env python3
"""
Process filing files directly and add them to the database
"""
import sys
import json
import sqlite3
from pathlib import Path
from typing import List, Dict, Any
from loguru import logger

# Add src to path
sys.path.append(str(Path(__file__).parent.parent))

from src.document_processing import DocumentProcessor
from src.vector_store import VectorStore
from config import settings


class FilingFileProcessor:
    """Process filing files and add them to the database"""
    
    def __init__(self):
        self.filings_dir = settings.filings_dir
        self.processor = DocumentProcessor()
    
    def parse_filing_filename(self, filename: str) -> Dict[str, str]:
        """Parse filing information from filename"""
        # Format: TSLA_10-Q_2023-10-20_0001628280-23-034847.txt
        parts = filename.replace('.txt', '').split('_')
        if len(parts) >= 4:
            ticker = parts[0]
            filing_type = parts[1]
            filing_date = parts[2]
            accession_number = parts[3]
            return {
                'ticker': ticker,
                'filing_type': filing_type,
                'filing_date': filing_date,
                'accession_number': accession_number
            }
        return {}
    
    def read_filing_content(self, file_path: Path) -> str:
        """Read filing content from file"""
        try:
            with open(file_path, 'r', encoding='utf-8') as f:
                return f.read()
        except Exception as e:
            logger.error(f"Error reading {file_path}: {e}")
            return ""
    
    def extract_sections(self, content: str) -> Dict[str, str]:
        """Extract sections from filing content"""
        sections = {}
        
        # Split content into sections based on headers
        lines = content.split('\n')
        current_section = "General"
        current_content = []
        
        for line in lines:
            line = line.strip()
            if not line:
                continue
                
            # Check if line is a section header (all caps, no numbers)
            if (line.isupper() and len(line) > 5 and 
                not any(char.isdigit() for char in line) and
                line not in ['TESLA, INC.', 'JPMORGAN CHASE & CO', 'THE GOLDMAN SACHS GROUP, INC.']):
                # Save previous section
                if current_content:
                    sections[current_section] = '\n'.join(current_content)
                
                # Start new section
                current_section = line
                current_content = []
            else:
                current_content.append(line)
        
        # Save last section
        if current_content:
            sections[current_section] = '\n'.join(current_content)
        
        return sections
    
    def add_filing_to_database(self, filing_info: Dict[str, str], sections: Dict[str, str]) -> int:
        """Add filing to database and return filing ID"""
        conn = sqlite3.connect(settings.sqlite_db_path)
        cursor = conn.cursor()
        
        # Insert filing
        cursor.execute('''
            INSERT OR REPLACE INTO filings
            (ticker, filing_type, filing_date, accession_number, company_name, sections)
            VALUES (?, ?, ?, ?, ?, ?)
        ''', (
            filing_info['ticker'],
            filing_info['filing_type'],
            filing_info['filing_date'],
            filing_info['accession_number'],
            f"{filing_info['ticker']} Company",  # Simple company name
            json.dumps(sections)
        ))
        
        filing_id = cursor.lastrowid
        conn.commit()
        conn.close()
        
        return filing_id
    
    def process_all_filing_files(self):
        """Process all filing files in the filings directory"""
        logger.info("Starting filing file processing...")
        
        filing_files = list(self.filings_dir.glob("*.txt"))
        logger.info(f"Found {len(filing_files)} filing files")
        
        processed_count = 0
        for file_path in filing_files:
            try:
                # Parse filing info from filename
                filing_info = self.parse_filing_filename(file_path.name)
                if not filing_info:
                    logger.warning(f"Could not parse filename: {file_path.name}")
                    continue
                
                # Read filing content
                content = self.read_filing_content(file_path)
                if not content:
                    continue
                
                # Extract sections
                sections = self.extract_sections(content)
                logger.info(f"Extracted {len(sections)} sections from {file_path.name}")
                
                # Add to database
                filing_id = self.add_filing_to_database(filing_info, sections)
                logger.info(f"Added filing {filing_id} to database: {filing_info['ticker']} {filing_info['filing_type']}")
                
                processed_count += 1
                
            except Exception as e:
                logger.error(f"Error processing {file_path}: {e}")
        
        logger.info(f"Successfully processed {processed_count} filing files")
        
        # Process documents through existing pipeline
        if processed_count > 0:
            logger.info("Processing documents through existing pipeline...")
            self.processor.process_all_filings()
            
            # Export to parquet
            parquet_path = self.processor.export_chunks_to_parquet()
            logger.info(f"Exported chunks to: {parquet_path}")
            
            # Rebuild vector index
            logger.info("Rebuilding vector index...")
            vector_store = VectorStore()
            vector_store.rebuild_index()
            
            # Get stats
            stats = vector_store.get_collection_stats()
            logger.info(f"Vector index complete. Stats: {stats}")
        
        logger.info("Filing file processing complete!")


def main():
    """Main function"""
    processor = FilingFileProcessor()
    processor.process_all_filing_files()


if __name__ == "__main__":
    main() 