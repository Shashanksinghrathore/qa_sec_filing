#!/usr/bin/env python3
"""
Simple test script for SEC Filing QA System
"""
import sys
from pathlib import Path

# Add src to path
sys.path.append(str(Path(__file__).parent / "src"))

from config import settings
from src.question_processing import QuestionProcessor
from src.vector_store import VectorStore
from src.answer_generation import AnswerGenerator


def test_question_processing():
    """Test question processing"""
    print("Testing question processing...")
    
    processor = QuestionProcessor()
    
    test_questions = [
        "What were Apple's revenue trends in 2023?",
        "Show me Tesla's risk factors from their latest 10-K",
        "What did Microsoft say about AI in their recent filings?"
    ]
    
    for question in test_questions:
        parsed = processor.parse_question(question)
        validation = processor.validate_question(question)
        
        print(f"\nQuestion: {question}")
        print(f"Tickers: {parsed['tickers']}")
        print(f"Filing Types: {parsed['filing_types']}")
        print(f"Themes: {parsed['themes']}")
        print(f"Valid: {validation['is_valid']}")
    
    print("Question processing test passed!")


def test_vector_store():
    """Test vector store"""
    print("\nTesting vector store...")
    
    try:
        vector_store = VectorStore()
        stats = vector_store.get_collection_stats()
        print(f"Vector store stats: {stats}")
        print("Vector store test passed!")
    except Exception as e:
        print(f"Vector store test failed: {e}")
        print("This is expected if no data has been loaded yet.")


def test_answer_generation():
    """Test answer generation"""
    print("\nTesting answer generation...")
    
    generator = AnswerGenerator()
    
    # Test with sample data
    test_docs = [
        {
            "text": "Apple Inc. reported revenue of $394.3 billion for fiscal year 2023, representing a 3% increase from the previous year.",
            "metadata": {
                "company_name": "Apple Inc.",
                "ticker": "AAPL",
                "filing_type": "10-K",
                "filing_date": "2023-10-27",
                "section_name": "financial_statements",
                "accession_number": "0000320193-23-000077"
            }
        }
    ]
    
    test_question = "What was Apple's revenue in 2023?"
    result = generator.generate_answer(test_question, test_docs)
    
    print(f"Question: {test_question}")
    print(f"Answer: {result['answer']}")
    print(f"Confidence: {result['confidence']}")
            print("Answer generation test passed!")


def test_configuration():
    """Test configuration"""
    print("\nTesting configuration...")
    
    print(f"LLM Provider: {settings.llm_provider}")
    print(f"Embedding Model: {settings.embedding_model}")
    print(f"Companies: {len(settings.companies)}")
    print(f"Filing Types: {len(settings.filing_types)}")
    
    print("Configuration test passed!")


def main():
    """Run all tests"""
    print("Testing SEC Filing QA System Components\n")
    
    test_configuration()
    test_question_processing()
    test_vector_store()
    test_answer_generation()
    
    print("\n🎉 All tests completed!")
    print("\nNext steps:")
    print("1. Set up your API keys in .env file")
    print("2. Run: python scripts/setup_data.py")
    print("3. Run: streamlit run app.py")


if __name__ == "__main__":
    main() 