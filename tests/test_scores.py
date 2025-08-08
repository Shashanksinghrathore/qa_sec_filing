#!/usr/bin/env python3
"""
Test script to verify score calculations and display
"""
import sys
from pathlib import Path

# Add parent directory to path
sys.path.append(str(Path(__file__).parent))

from src.qa_system import SECQASystem
from loguru import logger


def test_score_display():
    """Test the score calculation and display"""
    logger.info("Testing Score Display")
    logger.info("=" * 50)
    
    # Initialize QA system
    qa_system = SECQASystem()
    
    # Test question
    test_question = "What was Apple's revenue in 2023?"
    logger.info(f"Test Question: {test_question}")
    
    # Process the question
    result = qa_system.process_question(test_question)
    
    # Display results
    logger.info(f"Answer: {result['answer'][:100]}...")
    logger.info(f"Confidence: {result['confidence']:.3f}")
    logger.info(f"Number of Sources: {result['num_sources']}")
    
    # Display detailed scores
    if "retrieved_docs" in result and result["retrieved_docs"]:
        logger.info("\nDetailed Search Scores:")
        logger.info("-" * 80)
        
        for i, doc in enumerate(result["retrieved_docs"][:3]):  # Show top 3
            metadata = doc.get("metadata", {})
            logger.info(f"Rank {i+1}:")
            logger.info(f"  Company: {metadata.get('company_name', 'Unknown')}")
            logger.info(f"  Ticker: {metadata.get('ticker', 'Unknown')}")
            logger.info(f"  Section: {metadata.get('section_name', 'Unknown')}")
            logger.info(f"  Semantic Score: {doc.get('semantic_score', 0):.3f}")
            logger.info(f"  Keyword Score: {doc.get('keyword_score', 0):.3f}")
            logger.info(f"  Combined Score: {doc.get('combined_score', 0):.3f}")
            logger.info("")
    else:
        logger.warning("No retrieved documents found!")
    
    # Test citations
    if result["citations"]:
        logger.info("📚 Citations:")
        for citation in result["citations"][:2]:  # Show first 2
            logger.info(f"  - {citation['company']} ({citation['ticker']}) - {citation['filing_type']} {citation['filing_date']}")
    
    logger.info("Score display test completed!")


if __name__ == "__main__":
    test_score_display() 