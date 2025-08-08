"""
Question processing module for parsing and understanding user queries
"""
import re
from typing import Dict, List, Optional, Any
from datetime import datetime, timedelta
from loguru import logger


class QuestionProcessor:
    """Processes and parses user questions to extract relevant information"""
    
    def __init__(self):
        # Common stock tickers
        self.tickers = [
            "AAPL", "MSFT", "GOOGL", "AMZN", "TSLA", "META", "NVDA", "NFLX",
            "JPM", "BAC", "WFC", "GS", "MS", "C", "USB", "PNC",
            "JNJ", "PFE", "UNH", "ABBV", "MRK", "TMO", "ABT", "DHR",
            "XOM", "CVX", "COP", "EOG", "SLB", "PSX", "VLO", "MPC",
            "PG", "KO", "PEP", "WMT", "HD", "MCD", "DIS", "NKE"
        ]
        
        # Company name to ticker mapping
        self.company_to_ticker = {
            "apple": "AAPL",
            "microsoft": "MSFT", 
            "google": "GOOGL",
            "alphabet": "GOOGL",
            "amazon": "AMZN",
            "tesla": "TSLA",
            "meta": "META",
            "facebook": "META",
            "nvidia": "NVDA",
            "netflix": "NFLX",
            "jpmorgan": "JPM",
            "jp morgan": "JPM",
            "bank of america": "BAC",
            "wells fargo": "WFC",
            "goldman sachs": "GS",
            "morgan stanley": "MS",
            "citigroup": "C",
            "us bancorp": "USB",
            "pnc": "PNC",
            "johnson & johnson": "JNJ",
            "pfizer": "PFE",
            "unitedhealth": "UNH",
            "abbvie": "ABBV",
            "merck": "MRK",
            "thermo fisher": "TMO",
            "abbott": "ABT",
            "danaher": "DHR",
            "exxon": "XOM",
            "chevron": "CVX",
            "conocophillips": "COP",
            "eog resources": "EOG",
            "schlumberger": "SLB",
            "phillips 66": "PSX",
            "valero": "VLO",
            "marathon petroleum": "MPC",
            "procter & gamble": "PG",
            "coca cola": "KO",
            "pepsico": "PEP",
            "walmart": "WMT",
            "home depot": "HD",
            "mcdonalds": "MCD",
            "disney": "DIS",
            "nike": "NKE"
        }
        
        # Filing types
        self.filing_types = [
            "10-K", "10-Q", "8-K", "DEF 14A", "Form 3", "Form 4", "Form 5",
            "10k", "10q", "8k", "def 14a", "form 3", "form 4", "form 5"
        ]
        
        # Time period patterns
        self.time_patterns = {
            "year": r"\b(20\d{2})\b",
            "quarter": r"\b(Q[1-4])\b",
            "month": r"\b(January|February|March|April|May|June|July|August|September|October|November|December)\b",
            "relative": r"\b(last|previous|recent|latest|current)\s+(year|quarter|month|week)\b",
            "date_range": r"\b(from|between)\s+(\d{4}-\d{2}-\d{2})\s+(to|and)\s+(\d{4}-\d{2}-\d{2})\b"
        }
        
        # Theme patterns
        self.theme_patterns = {
            "financial": r"\b(revenue|earnings|profit|loss|income|expense|revenue|sales|cost|margin)\b",
            "risk": r"\b(risk|threat|vulnerability|exposure|uncertainty|volatility)\b",
            "compensation": r"\b(compensation|salary|bonus|stock|option|executive|CEO|CFO|director)\b",
            "legal": r"\b(lawsuit|litigation|legal|regulatory|compliance|investigation)\b",
            "technology": r"\b(AI|artificial intelligence|machine learning|technology|digital|software|platform)\b",
            "research": r"\b(R&D|research|development|innovation|patent|intellectual property)\b",
            "acquisition": r"\b(acquisition|merger|M&A|buyout|takeover|consolidation)\b",
            "market": r"\b(market|competition|competitive|industry|sector|customer)\b"
        }
        
        # Multi-part question patterns
        self.multi_part_patterns = [
            r"\b(and|also|additionally|furthermore|moreover|besides|in addition)\b",
            r"\b(what about|how about|can you also|please also)\b",
            r"\b(compare|comparison|versus|vs|against)\b",
            r"\b(separately|individually|respectively)\b",
            r"\b(part 1|part 2|first|second|third|fourth)\b",
            r"\b(1\.|2\.|3\.|4\.|5\.)\s+",  # Numbered questions
            r"\b(question 1|question 2|q1|q2|q3|q4)\b",
            r"\b(also tell me|also show me|also provide)\b"
        ]
    
    def extract_tickers(self, question: str) -> List[str]:
        """Extract stock tickers from question"""
        found_tickers = []
        question_lower = question.lower()
        
        # Look for exact ticker matches (case insensitive)
        question_upper = question.upper()
        for ticker in self.tickers:
            # Use word boundaries to avoid partial matches
            pattern = r'\b' + re.escape(ticker) + r'\b'
            if re.search(pattern, question_upper):
                found_tickers.append(ticker)
        
        # Look for ticker patterns (e.g., $AAPL, AAPL stock)
        ticker_pattern = r'\$([A-Z]{1,5})|([A-Z]{1,5})\s+(stock|shares)'
        matches = re.finditer(ticker_pattern, question, re.IGNORECASE)
        
        for match in matches:
            ticker = match.group(1) or match.group(2)
            if ticker and ticker not in found_tickers:
                found_tickers.append(ticker)
        
        # Look for company names and map to tickers
        for company_name, ticker in self.company_to_ticker.items():
            # Use word boundaries to avoid partial matches
            pattern = r'\b' + re.escape(company_name) + r'\b'
            if re.search(pattern, question_lower):
                if ticker not in found_tickers:
                    found_tickers.append(ticker)
        
        return found_tickers
    
    def extract_filing_types(self, question: str) -> List[str]:
        """Extract filing types from question"""
        found_types = []
        
        for filing_type in self.filing_types:
            if filing_type.lower() in question.lower():
                found_types.append(filing_type.upper())
        
        return found_types
    
    def extract_time_periods(self, question: str) -> Dict[str, Any]:
        """Extract time periods from question"""
        time_info = {
            "year": None,
            "quarter": None,
            "month": None,
            "date_range": None,
            "relative": None
        }
        
        # Extract year
        year_match = re.search(self.time_patterns["year"], question)
        if year_match:
            time_info["year"] = int(year_match.group(1))
        
        # Extract quarter
        quarter_match = re.search(self.time_patterns["quarter"], question, re.IGNORECASE)
        if quarter_match:
            time_info["quarter"] = quarter_match.group(1).upper()
        
        # Extract month
        month_match = re.search(self.time_patterns["month"], question, re.IGNORECASE)
        if month_match:
            time_info["month"] = month_match.group(1)
        
        # Extract relative time
        relative_match = re.search(self.time_patterns["relative"], question, re.IGNORECASE)
        if relative_match:
            time_info["relative"] = {
                "type": relative_match.group(1),
                "unit": relative_match.group(2)
            }
        
        # Extract date range
        date_range_match = re.search(self.time_patterns["date_range"], question, re.IGNORECASE)
        if date_range_match:
            time_info["date_range"] = {
                "start": date_range_match.group(2),
                "end": date_range_match.group(4)
            }
        
        return time_info
    
    def extract_themes(self, question: str) -> List[str]:
        """Extract themes/topics from question"""
        found_themes = []
        
        for theme, pattern in self.theme_patterns.items():
            if re.search(pattern, question, re.IGNORECASE):
                found_themes.append(theme)
        
        return found_themes
    
    def build_search_filters(self, question: str) -> Dict[str, Any]:
        """Build search filters based on extracted information"""
        tickers = self.extract_tickers(question)
        filing_types = self.extract_filing_types(question)
        time_periods = self.extract_time_periods(question)
        themes = self.extract_themes(question)
        
        conditions = []
        
        if tickers:
            conditions.append({"ticker": {"$in": tickers}})
        
        if filing_types:
            conditions.append({"filing_type": {"$in": filing_types}})
        
        # Temporarily disable date filtering to fix the operator error
        # TODO: Implement proper ChromaDB date filtering
        # if time_periods["year"]:
        #     start_date = f"{time_periods['year']}-01-01"
        #     end_date = f"{time_periods['year']}-12-31"
        #     conditions.append({
        #         "filing_date": {
        #             "$gte": start_date,
        #             "$lte": end_date
        #         }
        #     })
        
        # Return the appropriate filter structure
        if len(conditions) == 0:
            return {}
        elif len(conditions) == 1:
            return conditions[0]
        else:
            return {"$and": conditions}
    
    def enhance_query(self, question: str) -> str:
        """Enhance the query with extracted information"""
        enhanced_parts = [question]
        
        # Add theme-specific terms
        themes = self.extract_themes(question)
        theme_enhancements = {
            "financial": "financial performance revenue earnings",
            "risk": "risk factors threats vulnerabilities",
            "compensation": "executive compensation salary bonus",
            "legal": "legal proceedings litigation regulatory",
            "technology": "technology AI artificial intelligence",
            "research": "research development R&D innovation",
            "acquisition": "acquisition merger M&A",
            "market": "market competition industry"
        }
        
        for theme in themes:
            if theme in theme_enhancements:
                enhanced_parts.append(theme_enhancements[theme])
        
        return " ".join(enhanced_parts)
    
    def detect_multi_part_question(self, question: str) -> Dict[str, Any]:
        """Detect if a question contains multiple parts"""
        question_lower = question.lower()
        
        # Check for explicit multi-part indicators
        has_multi_part_indicators = any(
            re.search(pattern, question_lower) 
            for pattern in self.multi_part_patterns
        )
        
        # Check for question separators
        separators = ["?", "!", "\n", ";", "|"]
        has_separators = any(sep in question for sep in separators)
        
        # Check for numbered or bulleted questions
        has_numbered_questions = bool(re.search(r'\d+\.\s+', question))
        
        # Check for "and" with question marks
        has_and_questions = bool(re.search(r'\band\b.*\?', question, re.IGNORECASE))
        
        is_multi_part = (
            has_multi_part_indicators or 
            has_separators or 
            has_numbered_questions or 
            has_and_questions
        )
        
        return {
            "is_multi_part": is_multi_part,
            "indicators": {
                "multi_part_indicators": has_multi_part_indicators,
                "separators": has_separators,
                "numbered_questions": has_numbered_questions,
                "and_questions": has_and_questions
            }
        }
    
    def split_multi_part_question(self, question: str) -> List[str]:
        """Split a multi-part question into individual questions"""
        if not self.detect_multi_part_question(question)["is_multi_part"]:
            return [question]
        
        # Split by common separators
        separators = ["\n", ";", "|"]
        for sep in separators:
            if sep in question:
                parts = [part.strip() for part in question.split(sep) if part.strip()]
                if len(parts) > 1:
                    return parts
        
        # Split by "and" with question marks
        and_pattern = r'\band\b(?=.*\?)'
        if re.search(and_pattern, question, re.IGNORECASE):
            parts = re.split(and_pattern, question, flags=re.IGNORECASE)
            parts = [part.strip() for part in parts if part.strip()]
            if len(parts) > 1:
                return parts
        
        # Split by numbered questions
        numbered_pattern = r'(\d+\.\s+)'
        if re.search(numbered_pattern, question):
            parts = re.split(numbered_pattern, question)
            # Reconstruct numbered parts
            reconstructed_parts = []
            current_part = ""
            for i, part in enumerate(parts):
                if re.match(r'\d+\.\s+', part):
                    if current_part.strip():
                        reconstructed_parts.append(current_part.strip())
                    current_part = part
                else:
                    current_part += part
            
            if current_part.strip():
                reconstructed_parts.append(current_part.strip())
            
            if len(reconstructed_parts) > 1:
                return reconstructed_parts
        
        # Split by multi-part indicators
        for pattern in self.multi_part_patterns:
            if re.search(pattern, question, re.IGNORECASE):
                # Try to split on the indicator
                parts = re.split(pattern, question, flags=re.IGNORECASE)
                parts = [part.strip() for part in parts if part.strip()]
                if len(parts) > 1:
                    return parts
        
        # If no clear split, return the original question
        return [question]
    
    def parse_multi_part_question(self, question: str) -> Dict[str, Any]:
        """Parse a question that may contain multiple parts"""
        multi_part_info = self.detect_multi_part_question(question)
        
        if multi_part_info["is_multi_part"]:
            sub_questions = self.split_multi_part_question(question)
            parsed_parts = []
            
            for i, sub_question in enumerate(sub_questions):
                parsed_part = self.parse_question(sub_question)
                parsed_part["part_number"] = i + 1
                parsed_part["sub_question"] = sub_question
                parsed_parts.append(parsed_part)
            
            return {
                "is_multi_part": True,
                "original_question": question,
                "parts": parsed_parts,
                "total_parts": len(parsed_parts),
                "multi_part_info": multi_part_info
            }
        else:
            return {
                "is_multi_part": False,
                "original_question": question,
                "parts": [self.parse_question(question)],
                "total_parts": 1,
                "multi_part_info": multi_part_info
            }
    
    def parse_question(self, question: str) -> Dict[str, Any]:
        """Complete question parsing"""
        return {
            "original_question": question,
            "tickers": self.extract_tickers(question),
            "filing_types": self.extract_filing_types(question),
            "time_periods": self.extract_time_periods(question),
            "themes": self.extract_themes(question),
            "search_filters": self.build_search_filters(question),
            "enhanced_query": self.enhance_query(question)
        }
    
    def validate_question(self, question: str) -> Dict[str, Any]:
        """Validate and provide suggestions for the question"""
        parsed = self.parse_question(question)
        
        validation = {
            "is_valid": True,
            "suggestions": [],
            "warnings": []
        }
        
        # Check if question is too short
        if len(question.split()) < 3:
            validation["is_valid"] = False
            validation["suggestions"].append("Please provide a more detailed question")
        
        # Check if no specific company is mentioned
        if not parsed["tickers"]:
            validation["warnings"].append("No specific company ticker found. Results may be broad.")
        
        # Check if no filing type is specified
        if not parsed["filing_types"]:
            validation["warnings"].append("No specific filing type mentioned. Searching all filing types.")
        
        # Check if no time period is specified
        if not any(parsed["time_periods"].values()):
            validation["warnings"].append("No time period specified. Searching recent filings.")
        
        return validation


if __name__ == "__main__":
    processor = QuestionProcessor()
    
    # Test questions
    test_questions = [
        "What were Apple's revenue trends in 2023?",
        "Show me Tesla's risk factors from their latest 10-K",
        "What did Microsoft say about AI in their recent filings?",
        "Executive compensation at Google in 2022",
        "JPMorgan's legal proceedings in the last quarter"
    ]
    
    for question in test_questions:
        print(f"\nQuestion: {question}")
        parsed = processor.parse_question(question)
        print(f"Parsed: {parsed}")
        validation = processor.validate_question(question)
        print(f"Validation: {validation}") 