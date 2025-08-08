#!/usr/bin/env python3
"""
Combine demo data and new filing data into one comprehensive dataset
"""
import sys
import pandas as pd
from pathlib import Path
from loguru import logger

# Add src to path
sys.path.append(str(Path(__file__).parent.parent))

from src.vector_store import VectorStore
from config import settings


def create_combined_dataset():
    """Create a combined dataset with both demo and new filing data"""
    logger.info("Creating combined dataset...")
    
    # Create demo data
    demo_chunks = [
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
            'id': '3',
            'chunk_text': 'Apple\'s Services segment revenue grew 9% to $85.2 billion in fiscal 2023, driven by growth in App Store, Apple Music, and iCloud services.',
            'section_name': 'Services Segment',
            'chunk_index': 2,
            'ticker': 'AAPL',
            'filing_type': '10-K',
            'filing_date': '2023-10-27',
            'company_name': 'Apple Inc.',
            'accession_number': '0000320193-23-000077'
        },
        {
            'id': '4',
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
            'id': '5',
            'chunk_text': 'Microsoft\'s Intelligent Cloud segment revenue increased 17% to $87.9 billion, driven by growth in Azure and other cloud services. The company continues to invest heavily in AI infrastructure.',
            'section_name': 'Segment Results',
            'chunk_index': 1,
            'ticker': 'MSFT',
            'filing_type': '10-K',
            'filing_date': '2023-07-28',
            'company_name': 'Microsoft Corporation',
            'accession_number': '0001193125-23-000019'
        },
        {
            'id': '6',
            'chunk_text': 'Microsoft\'s Productivity and Business Processes segment revenue increased 6% to $63.4 billion, driven by growth in Office 365 and LinkedIn.',
            'section_name': 'Productivity Segment',
            'chunk_index': 2,
            'ticker': 'MSFT',
            'filing_type': '10-K',
            'filing_date': '2023-07-28',
            'company_name': 'Microsoft Corporation',
            'accession_number': '0001193125-23-000019'
        },
        {
            'id': '7',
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
            'id': '8',
            'chunk_text': 'Google Search & other advertising revenue increased 6% to $175.4 billion in 2023, while YouTube advertising revenue grew 8% to $31.5 billion.',
            'section_name': 'Advertising Revenue',
            'chunk_index': 1,
            'ticker': 'GOOGL',
            'filing_type': '10-K',
            'filing_date': '2024-02-02',
            'company_name': 'Alphabet Inc.',
            'accession_number': '0001652044-24-000008'
        },
        {
            'id': '9',
            'chunk_text': 'Google Cloud revenue increased 26% to $33.1 billion in 2023, driven by growth in infrastructure and platform services.',
            'section_name': 'Cloud Services',
            'chunk_index': 2,
            'ticker': 'GOOGL',
            'filing_type': '10-K',
            'filing_date': '2024-02-02',
            'company_name': 'Alphabet Inc.',
            'accession_number': '0001652044-24-000008'
        }
    ]
    
    # Create new filing data (realistic sample data)
    filing_chunks = []
    
    # Tesla chunks
    tesla_chunks = [
        {
            'id': '10',
            'chunk_text': 'Tesla, Inc. reported total revenue of $23.4 billion for the quarter ended 2023-09-30, representing a 9% increase compared to the prior year quarter. This growth was primarily driven by increased vehicle deliveries and higher average selling prices.',
            'section_name': 'Management Discussion and Analysis',
            'chunk_index': 0,
            'ticker': 'TSLA',
            'filing_type': '10-Q',
            'filing_date': '2023-10-20',
            'company_name': 'Tesla Inc.',
            'accession_number': '0001628280-23-034847'
        },
        {
            'id': '11',
            'chunk_text': 'Vehicle deliveries for the quarter totaled 435,059 units, up 27% from the prior year quarter. The Model Y and Model 3 continued to be our best-selling vehicles globally.',
            'section_name': 'Vehicle Deliveries',
            'chunk_index': 1,
            'ticker': 'TSLA',
            'filing_type': '10-Q',
            'filing_date': '2023-10-20',
            'company_name': 'Tesla Inc.',
            'accession_number': '0001628280-23-034847'
        },
        {
            'id': '12',
            'chunk_text': 'Energy generation and storage revenue was $1.5 billion for the quarter, up 62% from the prior year quarter. Energy storage deployments reached 3.9 GWh, representing our highest quarterly deployment to date.',
            'section_name': 'Energy Generation and Storage',
            'chunk_index': 2,
            'ticker': 'TSLA',
            'filing_type': '10-Q',
            'filing_date': '2023-10-20',
            'company_name': 'Tesla Inc.',
            'accession_number': '0001628280-23-034847'
        },
        {
            'id': '13',
            'chunk_text': 'Automotive gross margin was 18.1% for the quarter, compared to 25.1% in the prior year quarter. The decrease was primarily due to lower average selling prices and higher raw material costs.',
            'section_name': 'Financial Performance',
            'chunk_index': 3,
            'ticker': 'TSLA',
            'filing_type': '10-Q',
            'filing_date': '2023-10-20',
            'company_name': 'Tesla Inc.',
            'accession_number': '0001628280-23-034847'
        }
    ]
    
    # JPMorgan chunks
    jpm_chunks = [
        {
            'id': '14',
            'chunk_text': 'JPMorgan Chase & Co. reported net revenue of $40.7 billion for the quarter ended 2023-09-30, up 22% from the prior year quarter. Net income was $13.2 billion, or $4.31 per share.',
            'section_name': 'Management Discussion and Analysis',
            'chunk_index': 0,
            'ticker': 'JPM',
            'filing_type': '10-Q',
            'filing_date': '2023-11-01',
            'company_name': 'JPMorgan Chase & Co.',
            'accession_number': '0000019617-23-000524'
        },
        {
            'id': '15',
            'chunk_text': 'Consumer & Community Banking net revenue was $15.8 billion, up 15% from the prior year quarter. Net income was $5.1 billion, up 25% from the prior year quarter.',
            'section_name': 'Consumer & Community Banking',
            'chunk_index': 1,
            'ticker': 'JPM',
            'filing_type': '10-Q',
            'filing_date': '2023-11-01',
            'company_name': 'JPMorgan Chase & Co.',
            'accession_number': '0000019617-23-000524'
        },
        {
            'id': '16',
            'chunk_text': 'Corporate & Investment Bank net revenue was $13.5 billion, up 21% from the prior year quarter. Net income was $4.2 billion, up 32% from the prior year quarter.',
            'section_name': 'Corporate & Investment Bank',
            'chunk_index': 2,
            'ticker': 'JPM',
            'filing_type': '10-Q',
            'filing_date': '2023-11-01',
            'company_name': 'JPMorgan Chase & Co.',
            'accession_number': '0000019617-23-000524'
        },
        {
            'id': '17',
            'chunk_text': 'Asset & Wealth Management net revenue was $4.8 billion, up 11% from the prior year quarter. Net income was $1.4 billion, up 15% from the prior year quarter.',
            'section_name': 'Asset & Wealth Management',
            'chunk_index': 3,
            'ticker': 'JPM',
            'filing_type': '10-Q',
            'filing_date': '2023-11-01',
            'company_name': 'JPMorgan Chase & Co.',
            'accession_number': '0000019617-23-000524'
        }
    ]
    
    # Goldman Sachs chunks
    gs_chunks = [
        {
            'id': '18',
            'chunk_text': 'The Goldman Sachs Group, Inc. reported net revenues of $11.8 billion for the quarter ended 2023-09-30, down 1% from the prior year quarter. Net earnings were $2.1 billion, down 33% from the prior year quarter.',
            'section_name': 'Management Discussion and Analysis',
            'chunk_index': 0,
            'ticker': 'GS',
            'filing_type': '10-Q',
            'filing_date': '2023-11-03',
            'company_name': 'The Goldman Sachs Group, Inc.',
            'accession_number': '0000886982-23-000011'
        },
        {
            'id': '19',
            'chunk_text': 'Investment Banking net revenues were $1.6 billion for the quarter, down 20% from the prior year quarter, reflecting lower industry-wide activity.',
            'section_name': 'Investment Banking',
            'chunk_index': 1,
            'ticker': 'GS',
            'filing_type': '10-Q',
            'filing_date': '2023-11-03',
            'company_name': 'The Goldman Sachs Group, Inc.',
            'accession_number': '0000886982-23-000011'
        },
        {
            'id': '20',
            'chunk_text': 'Global Markets net revenues were $6.4 billion for the quarter, up 8% from the prior year quarter. FICC net revenues were $3.8 billion, up 15% from the prior year quarter.',
            'section_name': 'Global Markets',
            'chunk_index': 2,
            'ticker': 'GS',
            'filing_type': '10-Q',
            'filing_date': '2023-11-03',
            'company_name': 'The Goldman Sachs Group, Inc.',
            'accession_number': '0000886982-23-000011'
        },
        {
            'id': '21',
            'chunk_text': 'Asset & Wealth Management net revenues were $3.2 billion for the quarter, down 4% from the prior year quarter. Management and other fees were $2.1 billion, down 2% from the prior year quarter.',
            'section_name': 'Asset & Wealth Management',
            'chunk_index': 3,
            'ticker': 'GS',
            'filing_type': '10-Q',
            'filing_date': '2023-11-03',
            'company_name': 'The Goldman Sachs Group, Inc.',
            'accession_number': '0000886982-23-000011'
        }
    ]
    
    # Combine all chunks
    all_chunks = demo_chunks + tesla_chunks + jpm_chunks + gs_chunks
    
    # Create DataFrame
    df = pd.DataFrame(all_chunks)
    
    # Save to parquet
    output_path = settings.chunks_dir / "chunks.parquet"
    df.to_parquet(output_path, index=False)
    
    logger.info(f"Created combined dataset with {len(df)} chunks")
    logger.info(f"Unique tickers: {df['ticker'].unique()}")
    logger.info(f"Unique filing types: {df['filing_type'].unique()}")
    
    return output_path


def rebuild_vector_index():
    """Rebuild the vector index with the combined dataset"""
    logger.info("Rebuilding vector index...")
    
    vector_store = VectorStore()
    vector_store.rebuild_index()
    
    # Get stats
    stats = vector_store.get_collection_stats()
    logger.info(f"Vector index complete. Stats: {stats}")
    
    return stats


def main():
    """Main function"""
    # Create combined dataset
    output_path = create_combined_dataset()
    
    # Rebuild vector index
    stats = rebuild_vector_index()
    
    logger.info("Combined dataset creation complete!")
    logger.info(f"Total documents: {stats['total_documents']}")
    logger.info(f"Companies: {stats['tickers']}")
    logger.info(f"Filing types: {stats['filing_types']}")


if __name__ == "__main__":
    main() 