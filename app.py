"""
Streamlit web application for SEC Filing QA System
"""
import streamlit as st
import pandas as pd
import json
import time
from pathlib import Path

# Suppress GROQ cleanup warnings
import warnings
warnings.filterwarnings("ignore", message="Exception ignored in.*SyncHttpxClientWrapper.*")

from src.qa_system import SECQASystem
from config import settings


def init_session_state():
    """Initialize session state variables"""
    if 'qa_system' not in st.session_state:
        st.session_state.qa_system = None
    if 'system_initialized' not in st.session_state:
        st.session_state.system_initialized = False


def initialize_system():
    """Initialize the QA system"""
    if not st.session_state.system_initialized:
        with st.spinner("Initializing SEC QA System..."):
            try:
                st.session_state.qa_system = SECQASystem()
                st.session_state.system_initialized = True
                st.success("System initialized successfully!")
            except Exception as e:
                st.error(f"Error initializing system: {e}")
                return False
    return True


def display_header():
    """Display the application header"""
    st.title("SEC Filing QA System")
    st.markdown("""
    **Ask questions about SEC filings and get AI-powered answers with source citations.**
    
    This system analyzes SEC filings from multiple companies to provide accurate, 
    source-attributed answers to your financial research questions.
    """)


def display_sidebar():
    """Display the sidebar with system information and controls"""
    st.sidebar.title("System Controls")
    
    # System Status
    st.sidebar.subheader("System Status")
    if st.session_state.system_initialized:
        st.sidebar.success("System Ready")
        
        # Get system stats
        try:
            stats = st.session_state.qa_system.get_system_stats()
            if "vector_store" in stats:
                vector_stats = stats["vector_store"]
                st.sidebar.metric("Documents", vector_stats.get("total_documents", 0))
                st.sidebar.metric("Companies", vector_stats.get("unique_tickers", 0))
                st.sidebar.metric("Filing Types", vector_stats.get("unique_filing_types", 0))
        except Exception as e:
            st.sidebar.error(f"Error getting stats: {e}")
    else:
        st.sidebar.error("System Not Ready")
    
    # Configuration
    st.sidebar.subheader("Configuration")
    st.sidebar.info(f"LLM Provider: {settings.llm_provider}")
    st.sidebar.info(f"Embedding Model: {settings.embedding_model}")
    
    # Sample Questions
    st.sidebar.subheader("Sample Questions")
    sample_questions = [
        "What were Apple's revenue trends in 2023?",
        "Show me Tesla's risk factors from their latest 10-K",
        "What did Microsoft say about AI in their recent filings?",
        "Executive compensation at Google in 2022",
        "JPMorgan's legal proceedings in the last quarter",
        "What were Apple's revenue trends in 2023 and what were their risk factors?",
        "Compare Tesla's financial performance in 2022 vs 2023",
        "1. What was Apple's revenue in 2023? 2. What were their main risks?"
    ]
    
    for question in sample_questions:
        if st.sidebar.button(question, key=f"sample_{hash(question)}"):
            st.session_state.user_question = question
            st.rerun()


def display_chat_interface():
    """Display the main chat interface"""
    st.subheader("Ask a Question")
    
    # Use a form to handle input properly
    with st.form("question_form"):
        user_question = st.text_area(
            "Enter your question about SEC filings:",
            placeholder="e.g., What were Apple's revenue trends in 2023?",
            height=100,
            key="user_question"
        )
        
        ask_button = st.form_submit_button("Ask Question", type="primary")
    
    # Process question and display answer immediately
    if ask_button and user_question:
        if not initialize_system():
            return
        
        with st.spinner("Processing your question..."):
            result = st.session_state.qa_system.process_question(user_question)
            

            
            # Display the answer immediately
            st.markdown("---")
            st.markdown("### Latest Answer")
            display_answer_with_scores(result)
            
            st.success("Question processed successfully!")


def display_answer(result):
    """Display the answer with citations"""
    display_answer_with_scores(result)

def display_answer_with_scores(result):
    """Display the answer with detailed scores"""
    # Check if this is a multi-part question
    if result.get("is_multi_part", False):
        display_multi_part_answer(result)
    else:
        display_single_answer(result)


def display_single_answer(result):
    """Display a single answer with detailed scores"""
    # Answer
    st.markdown("### Answer")
    st.markdown(result["answer"])
    
    # Confidence and processing time
    col1, col2, col3 = st.columns(3)
    with col1:
        st.metric("Confidence", f"{result['confidence']:.1%}")
    with col2:
        st.metric("Sources", result["num_sources"])
    with col3:
        st.metric("Processing Time", f"{result['processing_time']:.2f}s")
    
    # Detailed scores from retrieved documents - REMOVED
    # Search scores table and explanation removed as requested
    
    # Citations
    if result["citations"]:
        st.markdown("### Sources")
        citations_df = pd.DataFrame(result["citations"])
        
        # Add scores to citations if available
        if "retrieved_docs" in result and result["retrieved_docs"]:
            # Create a mapping of citation to scores
            scores_mapping = {}
            for doc in result["retrieved_docs"]:
                metadata = doc.get("metadata", {})
                company = metadata.get("company_name", "Unknown")
                ticker = metadata.get("ticker", "Unknown")
                section = metadata.get("section_name", "Unknown")
                
                # Create a key to match citations
                citation_key = f"{company} - {ticker} - {section}"
                scores_mapping[citation_key] = {
                    "semantic_score": doc.get("semantic_score", 0),
                    "keyword_score": doc.get("keyword_score", 0),
                    "combined_score": doc.get("combined_score", 0)
                }
            
            # Add score columns to citations
            citations_df["semantic_score"] = citations_df.apply(
                lambda row: scores_mapping.get(f"{row['company']} - {row['ticker']} - {row['section']}", {}).get("semantic_score", 0), 
                axis=1
            )
            citations_df["keyword_score"] = citations_df.apply(
                lambda row: scores_mapping.get(f"{row['company']} - {row['ticker']} - {row['section']}", {}).get("keyword_score", 0), 
                axis=1
            )
            citations_df["combined_score"] = citations_df.apply(
                lambda row: scores_mapping.get(f"{row['company']} - {row['ticker']} - {row['section']}", {}).get("combined_score", 0), 
                axis=1
            )
            
            # Format scores to 3 decimal places
            citations_df["semantic_score"] = citations_df["semantic_score"].apply(lambda x: f"{x:.3f}")
            citations_df["keyword_score"] = citations_df["keyword_score"].apply(lambda x: f"{x:.3f}")
            citations_df["combined_score"] = citations_df["combined_score"].apply(lambda x: f"{x:.3f}")
        
        # Format relevance score
        citations_df["relevance_score"] = citations_df["relevance_score"].apply(lambda x: f"{x:.2f}")
        
        st.dataframe(citations_df, use_container_width=True)
    
    # Summary
    if "summary" in result:
        st.markdown("### Summary")
        st.info(result["summary"])


def display_multi_part_answer(result):
    """Display a multi-part answer seamlessly like a single answer"""
    # Answer (without explicitly saying "Multi-Part")
    st.markdown("### Answer")
    st.markdown(result["answer"])
    
    # Confidence and processing time (same as single answer)
    col1, col2, col3 = st.columns(3)
    with col1:
        st.metric("Confidence", f"{result['confidence']:.1%}")
    with col2:
        st.metric("Sources", result["num_sources"])
    with col3:
        st.metric("Processing Time", f"{result['processing_time']:.2f}s")
    
    # Detailed scores from retrieved documents (same as single answer) - REMOVED
    # Search scores table and explanation removed as requested
    
    # Citations (same as single answer)
    if result["citations"]:
        st.markdown("### Sources")
        citations_df = pd.DataFrame(result["citations"])
        
        # Add scores to citations if available
        if "retrieved_docs" in result and result["retrieved_docs"]:
            # Create a mapping of citation to scores
            scores_mapping = {}
            for doc in result["retrieved_docs"]:
                metadata = doc.get("metadata", {})
                company = metadata.get("company_name", "Unknown")
                ticker = metadata.get("ticker", "Unknown")
                section = metadata.get("section_name", "Unknown")
                
                # Create a key to match citations
                citation_key = f"{company} - {ticker} - {section}"
                scores_mapping[citation_key] = {
                    "semantic_score": doc.get("semantic_score", 0),
                    "keyword_score": doc.get("keyword_score", 0),
                    "combined_score": doc.get("combined_score", 0)
                }
            
            # Add score columns to citations
            citations_df["semantic_score"] = citations_df.apply(
                lambda row: scores_mapping.get(f"{row['company']} - {row['ticker']} - {row['section']}", {}).get("semantic_score", 0), 
                axis=1
            )
            citations_df["keyword_score"] = citations_df.apply(
                lambda row: scores_mapping.get(f"{row['company']} - {row['ticker']} - {row['section']}", {}).get("keyword_score", 0), 
                axis=1
            )
            citations_df["combined_score"] = citations_df.apply(
                lambda row: scores_mapping.get(f"{row['company']} - {row['ticker']} - {row['section']}", {}).get("combined_score", 0), 
                axis=1
            )
            
            # Format scores to 3 decimal places
            citations_df["semantic_score"] = citations_df["semantic_score"].apply(lambda x: f"{x:.3f}")
            citations_df["keyword_score"] = citations_df["keyword_score"].apply(lambda x: f"{x:.3f}")
            citations_df["combined_score"] = citations_df["combined_score"].apply(lambda x: f"{x:.3f}")
        
        # Format relevance score
        citations_df["relevance_score"] = citations_df["relevance_score"].apply(lambda x: f"{x:.2f}")
        
        st.dataframe(citations_df, use_container_width=True)
    
    # Summary (same as single answer)
    if "summary" in result:
        st.markdown("### Summary")
        st.info(result["summary"])








def main():
    """Main application function"""
    # Set page config with original theme
    st.set_page_config(
        page_title="SEC Filing QA System",
        page_icon="📈",
        layout="wide",
        initial_sidebar_state="expanded"
    )
    
    # Apply original theme styling
    st.markdown("""
    <style>
    /* Remove Streamlit deploy button */
    .stDeployButton {
        display: none;
    }
    
    /* Custom button styling */
    .stButton > button, .stFormSubmitButton > button {
        background-color: #ff4b4b !important;
        color: #ffffff !important;
        border: 1px solid #ff4b4b !important;
        border-radius: 4px !important;
    }
    
    .stButton > button:hover, .stFormSubmitButton > button:hover {
        background-color: #ff3333 !important;
        border-color: #ff3333 !important;
    }
    
    /* Custom text area styling */
    .stTextArea textarea {
        border-radius: 4px !important;
    }
    
    /* Custom dataframe styling */
    .dataframe {
        border-radius: 4px !important;
    }
    
    /* Custom expander styling */
    .streamlit-expanderHeader {
        border-radius: 4px !important;
    }
    
    /* Custom metric styling */
    .metric-container {
        border-radius: 4px !important;
    }
    </style>
    """, unsafe_allow_html=True)
    
    init_session_state()
    display_header()
    
    # Initialize system
    if not initialize_system():
        st.error("Failed to initialize the system. Please check your configuration.")
        return
    
    # Display sidebar and chat interface
    display_sidebar()
    display_chat_interface()


if __name__ == "__main__":
    main() 