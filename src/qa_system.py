"""
Main QA System that orchestrates all components
"""
from typing import Dict, List, Any, Optional
from loguru import logger
import time

from src.question_processing import QuestionProcessor
from src.vector_store import VectorStore
from src.answer_generation import AnswerGenerator
from config import settings


class SECQASystem:
    """Main QA system for SEC filings"""
    
    def __init__(self):
        self.question_processor = QuestionProcessor()
        self.vector_store = VectorStore()
        self.answer_generator = AnswerGenerator()
        
        logger.info("SEC QA System initialized")
    
    def process_single_question(self, question: str) -> Dict[str, Any]:
        """Process a single question and generate an answer"""
        start_time = time.time()
        
        try:
            # Step 1: Parse and understand the question
            logger.info(f"Processing single question: {question}")
            parsed_question = self.question_processor.parse_question(question)
            validation = self.question_processor.validate_question(question)
            
            # Step 2: Retrieve relevant documents
            logger.info("Retrieving relevant documents...")
            retrieved_docs = self.vector_store.hybrid_search(
                query=parsed_question["enhanced_query"],
                filters=parsed_question["search_filters"]
            )
            
            # Step 3: Generate answer
            logger.info("Generating answer...")
            answer_result = self.answer_generator.generate_answer(question, retrieved_docs)
            
            # Step 4: Generate summary
            summary = self.answer_generator.generate_summary(question, retrieved_docs)
            
            # Calculate processing time
            processing_time = time.time() - start_time
            
            # Compile final result with safe field access
            result = {
                "question": question,
                "parsed_question": parsed_question,
                "validation": validation,
                "answer": answer_result.get("answer", "No answer generated"),
                "citations": answer_result.get("citations", []),
                "confidence": answer_result.get("confidence", 0.0),
                "num_sources": answer_result.get("num_sources", len(retrieved_docs)),
                "summary": summary,
                "processing_time": processing_time,
                "retrieved_docs": retrieved_docs[:5]  # Include top 5 for debugging
            }
            
            logger.info(f"Single question processed in {processing_time:.2f}s")
            return result
            
        except Exception as e:
            logger.error(f"Error processing single question: {e}")
            return {
                "question": question,
                "error": str(e),
                "answer": "Sorry, I encountered an error while processing your question. Please try again.",
                "citations": [],
                "confidence": 0.0,
                "num_sources": 0,
                "processing_time": time.time() - start_time
            }
    
    def process_multi_part_question(self, question: str) -> Dict[str, Any]:
        """Process a multi-part question and generate combined answer"""
        start_time = time.time()
        
        try:
            # Step 1: Parse the multi-part question
            logger.info(f"Processing multi-part question: {question}")
            multi_parsed = self.question_processor.parse_multi_part_question(question)
            
            if not multi_parsed["is_multi_part"]:
                # Fall back to single question processing
                return self.process_single_question(question)
            
            # Step 2: Process each part separately with context preservation
            part_results = []
            total_processing_time = 0
            
            # Extract context from original question (tickers, filing types, etc.)
            original_parsed = self.question_processor.parse_question(question)
            original_context = {
                "tickers": original_parsed.get("tickers", []),
                "filing_types": original_parsed.get("filing_types", []),
                "time_periods": original_parsed.get("time_periods", {}),
                "themes": original_parsed.get("themes", [])
            }
            
            for i, part in enumerate(multi_parsed["parts"]):
                logger.info(f"Processing part {i+1}/{len(multi_parsed['parts'])}: {part['sub_question']}")
                
                # Enhance the sub-question with context from original question
                enhanced_sub_question = self._enhance_sub_question_with_context(
                    part["sub_question"], original_context, question
                )
                
                part_result = self.process_single_question(enhanced_sub_question)
                part_result["part_number"] = i + 1
                part_result["sub_question"] = part["sub_question"]
                part_result["enhanced_sub_question"] = enhanced_sub_question
                part_results.append(part_result)
                
                total_processing_time += part_result["processing_time"]
            
            # Step 3: Generate combined answer
            logger.info("Generating combined answer for multi-part question...")
            combined_answer = self._combine_multi_part_answers(part_results)
            
            # Step 4: Compile final result
            final_result = {
                "question": question,
                "is_multi_part": True,
                "total_parts": len(part_results),
                "part_results": part_results,
                "answer": combined_answer,
                "citations": self._combine_citations(part_results),
                "confidence": self._calculate_combined_confidence(part_results),
                "num_sources": sum(result.get("num_sources", 0) for result in part_results),
                "processing_time": time.time() - start_time,
                "multi_part_info": multi_parsed["multi_part_info"]
            }
            
            logger.info(f"Multi-part question processed in {final_result['processing_time']:.2f}s")
            return final_result
            
        except Exception as e:
            logger.error(f"Error processing multi-part question: {e}")
            return {
                "question": question,
                "error": str(e),
                "answer": "Sorry, I encountered an error while processing your multi-part question. Please try again.",
                "citations": [],
                "confidence": 0.0,
                "num_sources": 0,
                "processing_time": time.time() - start_time
            }
    
    def _enhance_sub_question_with_context(self, sub_question: str, original_context: Dict[str, Any], original_question: str) -> str:
        """Enhance a sub-question with context from the original question"""
        enhanced_parts = [sub_question]
        
        # Add tickers if they exist in original context but not in sub-question
        original_tickers = original_context.get("tickers", [])
        if original_tickers:
            sub_question_lower = sub_question.lower()
            missing_tickers = []
            for ticker in original_tickers:
                # Check if ticker or its company name is not in sub-question
                ticker_found = False
                if ticker.lower() in sub_question_lower:
                    ticker_found = True
                else:
                    # Check if company name is in sub-question
                    for company_name, mapped_ticker in self.question_processor.company_to_ticker.items():
                        if mapped_ticker == ticker and company_name in sub_question_lower:
                            ticker_found = True
                            break
                
                if not ticker_found:
                    missing_tickers.append(ticker)
            
            if missing_tickers:
                ticker_text = ", ".join(missing_tickers)
                enhanced_parts.append(f"for {ticker_text}")
        
        # Add filing types if they exist in original context but not in sub-question
        original_filing_types = original_context.get("filing_types", [])
        if original_filing_types:
            sub_question_lower = sub_question.lower()
            missing_filing_types = []
            for filing_type in original_filing_types:
                if filing_type.lower() not in sub_question_lower:
                    missing_filing_types.append(filing_type)
            
            if missing_filing_types:
                filing_type_text = ", ".join(missing_filing_types)
                enhanced_parts.append(f"in {filing_type_text} filings")
        
        # Add time periods if they exist in original context but not in sub-question
        original_time_periods = original_context.get("time_periods", {})
        if original_time_periods.get("year"):
            year = original_time_periods["year"]
            if str(year) not in sub_question:
                enhanced_parts.append(f"in {year}")
        
        # Join the enhanced parts
        enhanced_question = " ".join(enhanced_parts)
        
        logger.info(f"Enhanced sub-question: '{sub_question}' -> '{enhanced_question}'")
        return enhanced_question
    
    def _combine_multi_part_answers(self, part_results: List[Dict[str, Any]]) -> str:
        """Combine answers from multiple parts into a coherent response"""
        if not part_results:
            return "No answers generated."
        
        combined_parts = []
        
        for i, result in enumerate(part_results):
            answer = result.get("answer", "No answer available")
            
            # Simply combine the answers without explicit part labels
            combined_parts.append(answer)
        
        # Join with a simple separator
        return "\n\n".join(combined_parts)
    
    def _combine_citations(self, part_results: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
        """Combine citations from multiple parts"""
        all_citations = []
        
        for i, result in enumerate(part_results):
            part_num = result.get("part_number", i + 1)
            citations = result.get("citations", [])
            
            for citation in citations:
                citation["part_number"] = part_num
                all_citations.append(citation)
        
        return all_citations
    
    def _calculate_combined_confidence(self, part_results: List[Dict[str, Any]]) -> float:
        """Calculate combined confidence score from multiple parts"""
        if not part_results:
            return 0.0
        
        confidences = [result.get("confidence", 0.0) for result in part_results]
        return sum(confidences) / len(confidences)
    
    def process_question(self, question: str) -> Dict[str, Any]:
        """Process a question (single or multi-part) and generate an answer"""
        # Check if it's a multi-part question
        multi_part_info = self.question_processor.detect_multi_part_question(question)
        
        if multi_part_info["is_multi_part"]:
            return self.process_multi_part_question(question)
        else:
            return self.process_single_question(question)
    
    def get_system_stats(self) -> Dict[str, Any]:
        """Get system statistics"""
        try:
            vector_stats = self.vector_store.get_collection_stats()
            
            return {
                "vector_store": vector_stats,
                "system_status": "operational",
                "llm_provider": settings.llm_provider,
                "embedding_model": settings.embedding_model
            }
        except Exception as e:
            logger.error(f"Error getting system stats: {e}")
            return {
                "error": str(e),
                "system_status": "error"
            }
    
    def search_documents(self, query: str, filters: Dict[str, Any] = None, 
                        n_results: int = None) -> List[Dict[str, Any]]:
        """Search for documents without generating an answer"""
        return self.vector_store.hybrid_search(query, n_results, filters)
    
    def get_available_companies(self) -> List[str]:
        """Get list of available companies"""
        stats = self.vector_store.get_collection_stats()
        return stats.get("tickers", [])
    
    def get_available_filing_types(self) -> List[str]:
        """Get list of available filing types"""
        stats = self.vector_store.get_collection_stats()
        return stats.get("filing_types", [])
    
    def get_available_sections(self) -> List[str]:
        """Get list of available sections"""
        stats = self.vector_store.get_collection_stats()
        return stats.get("sections", [])
    
    def test_system(self) -> Dict[str, Any]:
        """Test the system with sample questions"""
        test_questions = [
            "What were Apple's revenue trends in 2023?",
            "Show me Tesla's risk factors from their latest 10-K",
            "What did Microsoft say about AI in their recent filings?",
            "Executive compensation at Google in 2022",
            "JPMorgan's legal proceedings in the last quarter"
        ]
        
        results = []
        for question in test_questions:
            try:
                result = self.process_question(question)
                results.append({
                    "question": question,
                    "success": "error" not in result,
                    "confidence": result.get("confidence", 0.0),
                    "num_sources": result.get("num_sources", 0)
                })
            except Exception as e:
                results.append({
                    "question": question,
                    "success": False,
                    "error": str(e),
                    "confidence": 0.0,
                    "num_sources": 0
                })
        
        return {
            "test_results": results,
            "total_tests": len(test_questions),
            "successful_tests": sum(1 for r in results if r.get("success", False))
        }


if __name__ == "__main__":
    # Initialize the QA system
    qa_system = SECQASystem()
    
    # Test the system
    test_result = qa_system.test_system()
    print(f"System test results: {test_result}")
    
    # Get system stats
    stats = qa_system.get_system_stats()
    print(f"System stats: {stats}") 