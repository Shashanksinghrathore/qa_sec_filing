#!/usr/bin/env python3
"""
Demo script for SEC Filing QA System
Shows the system working with sample data without requiring API calls
"""
import sys
from pathlib import Path

# Add parent directory to path
sys.path.append(str(Path(__file__).parent))

from src.qa_system import SECQASystem
from loguru import logger


def create_sample_data():
    """Create sample data for demo purposes"""
    import pandas as pd
    import os
    
    # Create sample chunks data
    sample_chunks = [
        {
            'id': '1',
            'chunk_text': 'Apple Inc. reported total revenue of $394.3 billion for fiscal year 2023, representing a 2.8% decrease from the previous year. The decline was primarily due to lower iPhone sales in certain markets.',
            'section_name': 'Management Discussion and Analysis',
            'chunk_index': 0,
            'ticker': 'AAPL',
            'filing_type': '10-K',
            'filing_date': '2023-10-27',
            'company_name': 'Apple Inc.',
            'accession_number': '0000320193-23-000077'
        },
        {
            'id': '2',
            'chunk_text': 'Microsoft Corporation achieved revenue of $198.3 billion in fiscal year 2023, an increase of 7% compared to the prior year. This growth was driven by strong performance in cloud services and productivity software.',
            'section_name': 'Business Overview',
            'chunk_index': 0,
            'ticker': 'MSFT',
            'filing_type': '10-K',
            'filing_date': '2023-07-28',
            'company_name': 'Microsoft Corporation',
            'accession_number': '0001193125-23-000019'
        },
        {
            'id': '3',
            'chunk_text': 'Alphabet Inc. (Google) reported revenue of $307.4 billion for the year ended December 31, 2023, representing growth of 9% compared to 2022. The increase was primarily driven by growth in advertising revenue.',
            'section_name': 'Financial Results',
            'chunk_index': 0,
            'ticker': 'GOOGL',
            'filing_type': '10-K',
            'filing_date': '2024-02-02',
            'company_name': 'Alphabet Inc.',
            'accession_number': '0001652044-24-000008'
        },
        {
            'id': '4',
            'chunk_text': 'Apple\'s iPhone segment generated $200.6 billion in revenue during fiscal 2023, accounting for 51% of total revenue. The iPhone 15 series launched in September 2023 with strong initial demand.',
            'section_name': 'Product Segment Analysis',
            'chunk_index': 1,
            'ticker': 'AAPL',
            'filing_type': '10-K',
            'filing_date': '2023-10-27',
            'company_name': 'Apple Inc.',
            'accession_number': '0000320193-23-000077'
        },
        {
            'id': '5',
            'chunk_text': 'Microsoft\'s Intelligent Cloud segment revenue increased 17% to $87.9 billion, driven by growth in Azure and other cloud services. The company continues to invest heavily in AI infrastructure.',
            'section_name': 'Segment Results',
            'chunk_index': 1,
            'ticker': 'MSFT',
            'filing_type': '10-K',
            'filing_date': '2023-07-28',
            'company_name': 'Microsoft Corporation',
            'accession_number': '0001193125-23-000019'
        }
    ]
    
    # Create data directory if it doesn't exist
    os.makedirs('data/chunks', exist_ok=True)
    
    # Save to parquet
    df = pd.DataFrame(sample_chunks)
    df.to_parquet('data/chunks/chunks.parquet', index=False)
    
    logger.info(f"Created sample data with {len(sample_chunks)} chunks")
    return 'data/chunks/chunks.parquet'


def demo_qa_system():
    """Demo the QA system with sample data"""
    logger.info("Starting SEC Filing QA System Demo")
    logger.info("=" * 50)
    
    # Create sample data
    parquet_path = create_sample_data()
    
    # Initialize QA system
    qa_system = SECQASystem()
    
    # Test questions
    test_questions = [
        "What was Apple's revenue in 2023?",
        "How did Microsoft perform in 2023?",
        "What was Google's revenue growth?",
        "What percentage of Apple's revenue came from iPhone?",
        "How did Microsoft's cloud business perform?"
    ]
    
    logger.info("Testing sample questions:")
    logger.info("=" * 50)
    
    for i, question in enumerate(test_questions, 1):
        logger.info(f"\n{i}. Question: {question}")
        logger.info("-" * 30)
        
        try:
            result = qa_system.process_question(question)
            
            if 'error' in result:
                logger.error(f"Error: {result['error']}")
            else:
                logger.info(f"Answer: {result['answer']}")
                logger.info(f"Confidence: {result['confidence']:.2f}")
                logger.info(f"Sources: {result['num_sources']}")
                
                if result['citations']:
                    logger.info("Citations:")
                    for citation in result['citations'][:2]:  # Show first 2 citations
                        logger.info(f"  - {citation}")
                        
        except Exception as e:
            logger.error(f"Error processing question: {e}")
    
    logger.info("\n" + "=" * 50)
    logger.info("Demo completed successfully!")
    logger.info("You can now run 'streamlit run app.py' to use the web interface")


if __name__ == "__main__":
    demo_qa_system() 