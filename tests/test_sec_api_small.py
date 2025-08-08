#!/usr/bin/env python3
"""
Minimal SEC API test to avoid rate limits
"""
import sys
from pathlib import Path
sys.path.append(str(Path(__file__).parent / "src"))
from config import settings
from sec_api import QueryApi

def test_sec_api_minimal():
    print("Testing SEC API Integration (Minimal)")
    print("=" * 50)
    
    if not settings.sec_api_key or settings.sec_api_key == "your_sec_api_key_here":
        print("SEC API key not configured!")
        print("Please add your SEC API key to the .env file")
        return
    
    try:
        query_api = QueryApi(api_key=settings.sec_api_key)
        
        # Minimal query - just get 1 filing
        search_params = {
            "query": "ticker:AAPL AND formType:\"10-K\"",
            "from": "0",
            "size": "1",  # Only get 1 result
            "sort": [{"filedAt": {"order": "desc"}}],
        }
        
        print("Testing minimal SEC API query...")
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
        return True
        
    except Exception as e:
        print(f"SEC API test failed: {e}")
        if "429" in str(e):
            print("Rate limit exceeded. Please wait a while before trying again.")
        return False

if __name__ == "__main__":
    test_sec_api_minimal() 