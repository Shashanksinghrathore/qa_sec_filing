"""
Answer generation module using RAG with LLM integration
"""
import json
from typing import List, Dict, Any, Optional
from loguru import logger
import groq
from config import settings

# Suppress GROQ cleanup warnings
import warnings
warnings.filterwarnings("ignore", message="Exception ignored.*SyncHttpxClientWrapper.*")


class AnswerGenerator:
    """Generates answers using RAG with LLM"""
    
    def __init__(self, llm_provider: str = "groq"):
        self.llm_provider = llm_provider
        self.llm_model = settings.llm_model
        self.max_tokens = settings.max_tokens
        self.temperature = settings.temperature
        
        # Initialize LLM clients
        if self.llm_provider == "groq":
            if settings.groq_api_key and settings.groq_api_key != "your_groq_api_key_here":
                try:
                    # Initialize GROQ client with minimal parameters
                    self.groq_client = groq.Groq(api_key=settings.groq_api_key)
                except Exception as e:
                    logger.warning(f"GROQ client initialization failed: {e}")
                    self.groq_client = None
            else:
                logger.warning("GROQ API key not found")
                self.groq_client = None
        
        # Suppress GROQ cleanup warnings
        import warnings
        warnings.filterwarnings("ignore", message="Exception ignored.*SyncHttpxClientWrapper.*")

    
    def format_context(self, retrieved_docs: List[Dict[str, Any]]) -> str:
        """Format retrieved documents as context"""
        context_parts = []
        
        for i, doc in enumerate(retrieved_docs, 1):
            metadata = doc.get('metadata', {})
            context_parts.append(f"Document {i}:")
            context_parts.append(f"Company: {metadata.get('company_name', 'Unknown')}")
            context_parts.append(f"Ticker: {metadata.get('ticker', 'Unknown')}")
            context_parts.append(f"Filing Type: {metadata.get('filing_type', 'Unknown')}")
            context_parts.append(f"Date: {metadata.get('filing_date', 'Unknown')}")
            context_parts.append(f"Section: {metadata.get('section_name', 'Unknown')}")
            context_parts.append(f"Content: {doc.get('text', '')}")
            context_parts.append("---")
        
        return "\n".join(context_parts)
    
    def format_citations(self, retrieved_docs: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
        """Format citations for the answer"""
        citations = []
        
        for i, doc in enumerate(retrieved_docs, 1):
            metadata = doc.get('metadata', {})
            citation = {
                "id": i,
                "company": metadata.get('company_name', 'Unknown'),
                "ticker": metadata.get('ticker', 'Unknown'),
                "filing_type": metadata.get('filing_type', 'Unknown'),
                "filing_date": metadata.get('filing_date', 'Unknown'),
                "section": metadata.get('section_name', 'Unknown'),
                "accession_number": metadata.get('accession_number', 'Unknown'),
                "relevance_score": doc.get('combined_score', 0) if 'combined_score' in doc else doc.get('distance', 0)
            }
            citations.append(citation)
        
        return citations
    
    def generate_prompt(self, question: str, context: str) -> str:
        """Generate the prompt for the LLM"""
        prompt = f"""You are a financial research assistant specializing in SEC filings. Answer the user's question based on the provided context from SEC filings.

Context from SEC filings:
{context}

Question: {question}

Instructions:
1. Answer the question based ONLY on the provided context from SEC filings
2. Be specific and cite the source companies and filing information
3. If the context doesn't contain enough information to answer the question, say so
4. Use clear, professional language suitable for financial analysis
5. Include relevant numbers, dates, and company names from the filings
6. If there are multiple companies mentioned, distinguish between them clearly

Answer:"""
        
        return prompt
    
    def call_groq(self, prompt: str) -> str:
        """Call GROQ API"""
        if not self.groq_client:
            return "Error: GROQ API key not configured"
        
        try:
            response = self.groq_client.chat.completions.create(
                model=self.llm_model,
                messages=[
                    {"role": "system", "content": "You are a financial research assistant specializing in SEC filings."},
                    {"role": "user", "content": prompt}
                ],
                max_tokens=self.max_tokens,
                temperature=self.temperature
            )
            return response.choices[0].message.content
        except Exception as e:
            logger.error(f"Error calling GROQ API: {e}")
            return f"Error generating answer: {str(e)}"
    

    
    def generate_answer(self, question: str, retrieved_docs: List[Dict[str, Any]]) -> Dict[str, Any]:
        """Generate answer using RAG"""
        if not retrieved_docs:
            return {
                "answer": "I couldn't find any relevant information in the SEC filings to answer your question. Please try rephrasing your question or specifying a different company or time period.",
                "citations": [],
                "confidence": 0.0
            }
        
        # Format context and citations
        context = self.format_context(retrieved_docs)
        citations = self.format_citations(retrieved_docs)
        
        # Generate prompt
        prompt = self.generate_prompt(question, context)
        
        # Call appropriate LLM
        if self.llm_provider == "groq":
            answer = self.call_groq(prompt)

        else:
            answer = "Error: No LLM provider configured"
        
        # Calculate confidence based on relevance scores
        if retrieved_docs:
            avg_score = sum(doc.get('combined_score', 0) for doc in retrieved_docs) / len(retrieved_docs)
            confidence = min(avg_score, 1.0)
        else:
            confidence = 0.0
        
        return {
            "answer": answer,
            "citations": citations,
            "confidence": confidence,
            "num_sources": len(retrieved_docs)
        }
    
    def generate_summary(self, question: str, retrieved_docs: List[Dict[str, Any]]) -> str:
        """Generate a brief summary of the search results"""
        if not retrieved_docs:
            return "No relevant documents found."
        
        companies = set()
        filing_types = set()
        sections = set()
        
        for doc in retrieved_docs:
            metadata = doc.get('metadata', {})
            companies.add(metadata.get('company_name', 'Unknown'))
            filing_types.add(metadata.get('filing_type', 'Unknown'))
            sections.add(metadata.get('section_name', 'Unknown'))
        
        summary = f"Found {len(retrieved_docs)} relevant documents from "
        summary += f"{len(companies)} companies ({', '.join(companies)}) "
        summary += f"across {len(filing_types)} filing types ({', '.join(filing_types)}) "
        summary += f"covering {len(sections)} sections ({', '.join(sections)})."
        
        return summary
    
    def __del__(self):
        """Cleanup method to prevent GROQ client warnings"""
        try:
            if hasattr(self, 'groq_client') and self.groq_client:
                # Suppress stderr during cleanup to prevent GROQ warnings
                import sys
                import os
                stderr = sys.stderr
                sys.stderr = open(os.devnull, 'w')
                try:
                    # Cleanup GROQ client
                    pass
                finally:
                    sys.stderr = stderr
        except:
            pass


if __name__ == "__main__":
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
    print(f"Citations: {result['citations']}")
    print(f"Confidence: {result['confidence']}") 