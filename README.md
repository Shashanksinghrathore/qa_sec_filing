# SEC Filing Question Answering System

A comprehensive AI-powered question answering system for SEC filings that provides accurate, source-attributed answers to financial research questions.

## Features

- **Hybrid Search**: Combines semantic and keyword search for better results
- **Source Attribution**: Provides detailed citations for all answers
- **Modern Web Interface**: Beautiful Streamlit-based UI
- **Scalable Architecture**: Modular design for easy enhancements

## System Architecture

```
┌─────────────────┐    ┌─────────────────┐    ┌─────────────────┐
│   Data         │    │   Document      │    │   Vector        │
│   Ingestion    │───▶│   Processing    │───▶│   Store         │
└─────────────────┘    └─────────────────┘    └─────────────────┘
         │                       │                       │
         ▼                       ▼                       ▼
┌─────────────────┐    ┌─────────────────┐    ┌─────────────────┐
│   Question      │    │   Answer        │    │   Web           │
│   Processing    │    │   Generation    │    │   Interface     │
└─────────────────┘    └─────────────────┘    └─────────────────┘
```

### Components

1. **Data Ingestion** (`src/data_ingestion.py`)
   - Fetches SEC filings from sec-api.io
   - Parses HTML content and extracts sections
   - Stores metadata in SQLite database

2. **Document Processing** (`src/document_processing.py`)
   - Chunks documents by sections
   - Cleans and normalizes text
   - Exports to Parquet format

3. **Vector Store** (`src/vector_store.py`)
   - Generates embeddings using sentence-transformers
   - Implements hybrid search (semantic + keyword)
   - Uses ChromaDB for storage

4. **Question Processing** (`src/question_processing.py`)
   - Extracts entities (tickers, filing types, time periods)
   - Builds search filters
   - Enhances queries with relevant terms

5. **Answer Generation** (`src/answer_generation.py`)
   - Implements RAG (Retrieval-Augmented Generation)
   - Supports GROQ LLM
   - Generates citations and confidence scores

6. **Web Interface** (`app.py`)
   - Modern Streamlit application
   - Real-time chat interface
   - Real-time question processing

## Installation

### Prerequisites

- Python 3.8+
- API keys for:
  - [SEC API](https://sec-api.io/) (for filing data)
  - [GROQ](https://groq.com/) (for LLM)

### Setup

1. **Clone the repository**
   ```bash
   git clone <repository-url>
   cd qa_sec_filing
   ```

2. **Install dependencies**
   ```bash
   pip install -r requirements.txt
   ```

3. **Configure environment variables**
   ```bash
   cp .env.example .env
   ```
   
   Edit `.env` with your API keys:
   ```env
   SEC_API_KEY=your_sec_api_key
   GROQ_API_KEY=your_groq_api_key
   
   ```

4. **Setup data**
   ```bash
   python scripts/setup_data.py
   ```

5. **Run the application**
   ```bash
   streamlit run app.py
   ```


### Web Interface

1. **Ask Questions**: Use natural language to ask about SEC filings
   - "What were Apple's revenue trends in 2023?"
   - "Show me Tesla's risk factors from their latest 10-K"
   - "What did Microsoft say about AI in their recent filings?"

2. **View Results**: Get answers with:
   - Source citations
   - Confidence scores
   - Processing time
   - Document summaries

3. **Real-time Processing**: Immediate answers with source citations

### Programmatic Usage

```python
from src.qa_system import SECQASystem

# Initialize system
qa_system = SECQASystem()

# Ask a question
result = qa_system.process_question("What were Apple's revenue trends in 2023?")

# Access results
print(result["answer"])
print(result["citations"])
print(result["confidence"])
```

## API Integration

### SEC API
- Fetches filing metadata and content
- Supports filtering by ticker, filing type, date range
- Rate-limited to respect API limits

### LLM Integration
- **GROQ**: Fast inference with llama2-70b-4096

- Configurable temperature and max tokens

## Performance

- **Retrieval**: Hybrid search combines semantic (70%) and keyword (30%) scoring
- **Processing**: Parallel document processing with configurable chunk sizes
- **Storage**: Efficient Parquet format with SQLite metadata
- **Scalability**: Modular design supports adding new companies and filing types

## Testing

Run system tests:
```bash
python -m pytest tests/
```

Test individual components:
```bash
python src/data_ingestion.py
python src/document_processing.py
python src/vector_store.py
python src/qa_system.py
```

## Data Pipeline

1. **Ingestion**: Fetch filings from SEC API
2. **Processing**: Parse, chunk, and clean documents
3. **Indexing**: Generate embeddings and build vector index
4. **Querying**: Process questions and retrieve relevant documents
5. **Generation**: Generate answers using RAG with LLM

## File Structure

```
qa_sec_filing/
├── app.py                 # Streamlit web application
├── config.py             # Configuration settings
├── requirements.txt      # Python dependencies
├── README.md            # This file
├── .env                 # Environment variables
├── src/                 # Source code
│   ├── __init__.py
│   ├── data_ingestion.py
│   ├── document_processing.py
│   ├── vector_store.py
│   ├── question_processing.py
│   ├── answer_generation.py
│   └── qa_system.py
├── scripts/             # Utility scripts
│   └── setup_data.py
├── data/                # Data storage
│   ├── filings/         # Raw SEC filings
│   ├── chunks/          # Processed chunks
│   └── vector_db/       # Vector database
└── tests/               # Test files
```

## Contributing

1. Fork the repository
2. Create a feature branch
3. Make your changes
4. Add tests
5. Submit a pull request

## License

This project is licensed under the MIT License - see the LICENSE file for details.


- [SEC API](https://sec-api.io/) for filing data
- [GROQ](https://groq.com/) for fast LLM inference
- [ChromaDB](https://www.trychroma.com/) for vector storage
- [Streamlit](https://streamlit.io/) for the web interface
- [Sentence Transformers](https://www.sbert.net/) for embeddings

