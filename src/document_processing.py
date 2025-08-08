"""
Document processing module for chunking and structuring SEC filings
"""
import re
import json
from typing import List, Dict, Any, Optional
from pathlib import Path
import sqlite3
from loguru import logger
import pandas as pd

from config import settings


class DocumentProcessor:
    """Handles document chunking and processing"""
    
    def __init__(self):
        self.chunk_size = settings.chunk_size
        self.chunk_overlap = settings.chunk_overlap
    
    def clean_text(self, text: str) -> str:
        """Clean and normalize text"""
        # Remove extra whitespace
        text = re.sub(r'\s+', ' ', text)
        # Remove special characters but keep important ones
        text = re.sub(r'[^\w\s\.\,\;\:\!\?\-\(\)\[\]\{\}]', '', text)
        return text.strip()
    
    def split_into_chunks(self, text: str, section_name: str = "") -> List[Dict[str, Any]]:
        """Split text into overlapping chunks"""
        chunks = []
        words = text.split()
        
        if len(words) <= self.chunk_size:
            return [{
                "text": self.clean_text(text),
                "section": section_name,
                "start_word": 0,
                "end_word": len(words)
            }]
        
        for i in range(0, len(words), self.chunk_size - self.chunk_overlap):
            end_idx = min(i + self.chunk_size, len(words))
            chunk_text = " ".join(words[i:end_idx])
            
            chunks.append({
                "text": self.clean_text(chunk_text),
                "section": section_name,
                "start_word": i,
                "end_word": end_idx
            })
            
            if end_idx >= len(words):
                break
        
        return chunks
    
    def process_filing_sections(self, filing_id: int, sections: Dict[str, str]) -> List[Dict[str, Any]]:
        """Process all sections of a filing"""
        all_chunks = []
        
        for section_name, section_text in sections.items():
            if not section_text or len(section_text.strip()) < 100:
                continue
            
            chunks = self.split_into_chunks(section_text, section_name)
            
            for i, chunk in enumerate(chunks):
                chunk_data = {
                    "filing_id": filing_id,
                    "section_name": chunk["section"],
                    "chunk_text": chunk["text"],
                    "chunk_index": i,
                    "metadata": {
                        "start_word": chunk["start_word"],
                        "end_word": chunk["end_word"],
                        "section": section_name
                    }
                }
                all_chunks.append(chunk_data)
        
        return all_chunks
    
    def store_chunks(self, chunks: List[Dict[str, Any]]) -> None:
        """Store chunks in database"""
        conn = sqlite3.connect(settings.sqlite_db_path)
        cursor = conn.cursor()
        
        for chunk in chunks:
            cursor.execute('''
                INSERT INTO chunks 
                (filing_id, section_name, chunk_text, chunk_index)
                VALUES (?, ?, ?, ?)
            ''', (
                chunk["filing_id"],
                chunk["section_name"],
                chunk["chunk_text"],
                chunk["chunk_index"]
            ))
        
        conn.commit()
        conn.close()
    
    def process_all_filings(self):
        """Process all filings in the database"""
        conn = sqlite3.connect(settings.sqlite_db_path)
        cursor = conn.cursor()
        
        # Get all filings that haven't been chunked yet
        cursor.execute('''
            SELECT f.id, f.sections, f.ticker, f.filing_type, f.filing_date
            FROM filings f
            LEFT JOIN chunks c ON f.id = c.filing_id
            WHERE c.id IS NULL
        ''')
        
        filings = cursor.fetchall()
        conn.close()
        
        for filing_id, sections_json, ticker, filing_type, filing_date in filings:
            try:
                sections = json.loads(sections_json) if sections_json else {}
                chunks = self.process_filing_sections(filing_id, sections)
                
                if chunks:
                    self.store_chunks(chunks)
                    logger.info(f"Processed {len(chunks)} chunks for filing {filing_id} ({ticker} {filing_type})")
                
            except Exception as e:
                logger.error(f"Error processing filing {filing_id}: {e}")
    
    def get_chunk_stats(self) -> Dict[str, Any]:
        """Get statistics about chunks"""
        conn = sqlite3.connect(settings.sqlite_db_path)
        cursor = conn.cursor()
        
        cursor.execute("SELECT COUNT(*) FROM chunks")
        total_chunks = cursor.fetchone()[0]
        
        cursor.execute("SELECT COUNT(DISTINCT filing_id) FROM chunks")
        filings_with_chunks = cursor.fetchone()[0]
        
        cursor.execute("SELECT COUNT(DISTINCT section_name) FROM chunks")
        unique_sections = cursor.fetchone()[0]
        
        cursor.execute("""
            SELECT section_name, COUNT(*) as count
            FROM chunks
            GROUP BY section_name
            ORDER BY count DESC
        """)
        section_stats = dict(cursor.fetchall())
        
        conn.close()
        
        return {
            "total_chunks": total_chunks,
            "filings_with_chunks": filings_with_chunks,
            "unique_sections": unique_sections,
            "section_stats": section_stats
        }
    
    def export_chunks_to_parquet(self, output_path: str = None):
        """Export chunks to Parquet format for vector processing"""
        if output_path is None:
            output_path = settings.chunks_dir / "chunks.parquet"
        
        conn = sqlite3.connect(settings.sqlite_db_path)
        
        query = '''
            SELECT 
                c.id,
                c.chunk_text,
                c.section_name,
                c.chunk_index,
                f.ticker,
                f.filing_type,
                f.filing_date,
                f.company_name,
                f.accession_number
            FROM chunks c
            JOIN filings f ON c.filing_id = f.id
        '''
        
        df = pd.read_sql_query(query, conn)
        conn.close()
        
        # Add metadata column
        df['metadata'] = df.apply(lambda row: {
            'ticker': row['ticker'],
            'filing_type': row['filing_type'],
            'filing_date': row['filing_date'],
            'company_name': row['company_name'],
            'accession_number': row['accession_number'],
            'section_name': row['section_name'],
            'chunk_index': row['chunk_index']
        }, axis=1)
        
        df.to_parquet(output_path, index=False)
        logger.info(f"Exported {len(df)} chunks to {output_path}")
        
        return output_path


if __name__ == "__main__":
    processor = DocumentProcessor()
    processor.process_all_filings()
    stats = processor.get_chunk_stats()
    print(f"Processing complete. Stats: {stats}")
    
    # Export to parquet
    processor.export_chunks_to_parquet() 