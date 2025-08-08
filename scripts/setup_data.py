#!/usr/bin/env python3
"""
Data setup script for SEC Filing QA System
Fetches and processes SEC filings to build the knowledge base
"""
import sys
from pathlib import Path

# Add parent directory to path so we can import from src
sys.path.append(str(Path(__file__).parent.parent))

from src.data_ingestion import SECDataIngestion
from src.document_processing import DocumentProcessor
from src.vector_store import VectorStore
from config import settings
from loguru import logger


def main():
    """Main setup function"""
    logger.info("Starting SEC Filing QA System data setup...")
    
    # Step 1: Data Ingestion - Process only a few companies to stay within API limits
    logger.info("Step 1: Fetching SEC filings...")
    ingestion = SECDataIngestion()
    
    # Process only 3 companies and 2 filing types to stay within free limit
    test_companies = ["AAPL", "MSFT", "GOOGL"]  # Reduced from full list
    test_filing_types = ["10-K", "10-Q"]  # Reduced from full list
    
    # Temporarily override settings for testing
    original_companies = settings.companies
    original_filing_types = settings.filing_types
    
    # Override settings for this run
    settings.companies = test_companies
    settings.filing_types = test_filing_types
    
    try:
        # Process filings for the last 6 months (reduced from 1 year)
        ingestion.process_filings(days_back=180)
        
        # Get ingestion stats
        ingestion_stats = ingestion.get_filing_stats()
        logger.info(f"Ingestion complete. Stats: {ingestion_stats}")
        
        # Step 2: Document Processing
        logger.info("Step 2: Processing documents...")
        processor = DocumentProcessor()
        processor.process_all_filings()
        
        # Get processing stats
        processing_stats = processor.get_chunk_stats()
        logger.info(f"Processing complete. Stats: {processing_stats}")
        
        # Export to parquet
        parquet_path = processor.export_chunks_to_parquet()
        logger.info(f"Exported chunks to: {parquet_path}")
        
        # Step 3: Vector Index Building
        logger.info("Step 3: Building vector index...")
        vector_store = VectorStore()
        vector_store.rebuild_index()
        
        # Get vector store stats
        vector_stats = vector_store.get_collection_stats()
        logger.info(f"Vector index complete. Stats: {vector_stats}")
        
        logger.info("Data setup complete! You can now run the web application.")
        
    finally:
        # Restore original settings
        settings.companies = original_companies
        settings.filing_types = original_filing_types


if __name__ == "__main__":
    main() 