"""
Configuration module for SEC Filing QA System
"""
from typing import List, Optional
from pydantic import Field, field_validator
from pydantic_settings import BaseSettings
from pathlib import Path


class Settings(BaseSettings):
    """Application settings and configuration"""
    
    # API Keys
    groq_api_key: Optional[str] = Field(None, env="GROQ_API_KEY")
    sec_api_key: Optional[str] = Field(None, env="SEC_API_KEY")
    
    # Data paths
    data_dir: Path = Field(Path("data"), env="DATA_DIR")
    filings_dir: Path = Field(Path("data/filings"), env="FILINGS_DIR")
    chunks_dir: Path = Field(Path("data/chunks"), env="CHUNKS_DIR")
    vector_db_path: Path = Field(Path("data/vector_db"), env="VECTOR_DB_PATH")
    
    # Database
    sqlite_db_path: Path = Field(Path("data/sec_filings.db"), env="SQLITE_DB_PATH")
    
    # Model settings
    embedding_model: str = Field("all-MiniLM-L6-v2", env="EMBEDDING_MODEL")
    chunk_size: int = Field(1000, env="CHUNK_SIZE")
    chunk_overlap: int = Field(200, env="CHUNK_OVERLAP")
    
    # Retrieval settings
    top_k_retrieval: int = Field(10, env="TOP_K_RETRIEVAL")
    similarity_threshold: float = Field(0.7, env="SIMILARITY_THRESHOLD")
    
    # LLM settings
    llm_provider: str = Field("groq", env="LLM_PROVIDER")
    llm_model: str = Field("llama3-8b-8192", env="LLM_MODEL")  # Valid GROQ model
    max_tokens: int = Field(1000, env="MAX_TOKENS")
    temperature: float = Field(0.1, env="TEMPERATURE")
    
    # SEC API settings - default values
    companies: List[str] = Field([
        "AAPL", "MSFT", "GOOGL", "AMZN", "TSLA",  # Tech
        "JPM", "BAC", "WFC", "GS", "MS",           # Finance
        "JNJ", "PFE", "UNH", "ABBV", "MRK",        # Healthcare
        "XOM", "CVX", "COP", "EOG", "SLB",         # Energy
        "PG", "KO", "PEP", "WMT", "HD"             # Consumer
    ])
    
    filing_types: List[str] = Field([
        "10-K", "10-Q", "8-K", "DEF 14A", "Form 3", "Form 4", "Form 5"
    ])
    
    # Web interface
    streamlit_port: int = Field(8501, env="STREAMLIT_PORT")
    streamlit_host: str = Field("localhost", env="STREAMLIT_HOST")
    
    @field_validator('companies', mode='before')
    @classmethod
    def parse_companies(cls, v):
        if isinstance(v, str):
            return [company.strip() for company in v.split(',')]
        return v
    
    @field_validator('filing_types', mode='before')
    @classmethod
    def parse_filing_types(cls, v):
        if isinstance(v, str):
            return [filing_type.strip() for filing_type in v.split(',')]
        return v
    
    class Config:
        env_file = ".env"
        case_sensitive = False
        extra = "ignore"  # Allow extra fields from environment


# Global settings instance
settings = Settings() 