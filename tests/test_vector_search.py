#!/usr/bin/env python3
"""
Test script to debug vector search functionality
"""
import sys
from pathlib import Path

# Add parent directory to path
sys.path.append(str(Path(__file__).parent))

from src.vector_store import VectorStore
from loguru import logger

def test_vector_search():
    """Test vector search functionality"""
    logger.info("Testing Vector Search")
    logger.info("=" * 50)
    
    # Initialize vector store
    vector_store = VectorStore()
    
    # Get collection stats
    stats = vector_store.get_collection_stats()
    logger.info(f"Collection stats: {stats}")
    
    # Test simple search without filters
    logger.info("\nTesting search without filters...")
    results = vector_store.search_similar("Apple revenue", n_results=3)
    logger.info(f"Found {len(results)} results")
    
    for i, result in enumerate(results):
        logger.info(f"Result {i+1}:")
        logger.info(f"  Text: {result['text'][:100]}...")
        logger.info(f"  Metadata: {result['metadata']}")
        logger.info(f"  Distance: {result['distance']}")
    
    # Test search with ticker filter
    logger.info("\nTesting search with ticker filter...")
    results = vector_store.search_similar("revenue", n_results=3, filters={"ticker": {"$in": ["AAPL"]}})
    logger.info(f"Found {len(results)} results for AAPL")
    
    for i, result in enumerate(results):
        logger.info(f"Result {i+1}:")
        logger.info(f"  Text: {result['text'][:100]}...")
        logger.info(f"  Metadata: {result['metadata']}")
        logger.info(f"  Distance: {result['distance']}")
    
    # Test hybrid search
    logger.info("\nTesting hybrid search...")
    results = vector_store.hybrid_search("Apple revenue", n_results=3)
    logger.info(f"Found {len(results)} results")
    
    for i, result in enumerate(results):
        logger.info(f"Result {i+1}:")
        logger.info(f"  Text: {result['text'][:100]}...")
        logger.info(f"  Combined Score: {result['combined_score']}")
        logger.info(f"  Metadata: {result['metadata']}")

if __name__ == "__main__":
    test_vector_search() 