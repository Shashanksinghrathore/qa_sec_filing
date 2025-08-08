#!/usr/bin/env python3
"""
Test script for SEC API integration
"""
import sys
from pathlib import Path

# Add src to path
sys.path.append(str(Path(__file__).parent / "src"))

from config import settings
from sec_api import QueryApi


def test_sec_api():
    """Test the SEC API integration"""
    print("Testing SEC API Integration")
    print("=" * 50)
    
    if not settings.sec_api_key or settings.sec_api_key == "your_sec_api_key_here":
        print("SEC API key not configured!")
        print("Please add your SEC API key to the .env file")
        return
    
    try:
        # Initialize the Query API
        query_api = QueryApi(api_key=settings.sec_api_key)
        
        # Test query for Apple's recent 10-K filings
        search_params = {
            "query": "ticker:AAPL AND formType:\"10-K\"",
            "from": "0",
            "size": "5",
            "sort": [{"filedAt": {"order": "desc"}}],
        }
        
        print("Testing SEC API query...")
        response = query_api.get_filings(search_params)
        
        print(f"API call successful!")
        print(f"Total filings found: {response.get('total', {}).get('value', 0)}")
        print(f"Filings returned: {len(response.get('filings', []))}")
        
        if response.get('filings'):
            print("\nSample filing data:")
            filing = response['filings'][0]
            print(f"  Ticker: {filing.get('ticker')}")
            print(f"  Form Type: {filing.get('formType')}")
            print(f"  Company: {filing.get('companyName')}")
            print(f"  Filed At: {filing.get('filedAt')}")
            print(f"  Accession No: {filing.get('accessionNo')}")
        
        print("\nSEC API integration test passed!")
        
    except Exception as e:
        print(f"SEC API test failed: {e}")
        print("Please check your API key and internet connection")


if __name__ == "__main__":
    test_sec_api() 