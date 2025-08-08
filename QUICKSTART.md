# Quick Start Guide

Get the SEC Filing QA System up and running

### 1. Install Dependencies
```bash
pip install -r requirements.txt
```

### 2. Set Up Environment
```bash
# Copy the example environment file
cp env_example.txt .env

# Edit .env with your API keys
# You'll need:
# - SEC_API_KEY from https://sec-api.io/
# - GROQ_API_KEY from https://groq.com/
```

### 3. Test the System
```bash
python test_system.py
```

### 4. Load Data (Optional)
If you want to fetch real SEC filings:
```bash
python scripts/setup_data.py
```

### 5. Run the Web App
```bash
streamlit run app.py
```

## Try It Out

1. **Open your browser** to `http://localhost:8501`
2. **Ask a question** like:
   - "What were Apple's revenue trends in 2023?"
   - "Show me Tesla's risk factors from their latest 10-K"
   - "What did Microsoft say about AI in their recent filings?"

## Configuration

The system is pre-configured with:
- **5+ companies** across tech, finance
- **2 filing types** including 10-K, 10-Q
- **Hybrid search** combining semantic and keyword matching
- **GROQ LLM** for fast inference

### What you get

- **Accurate answers** with source citations
- **Confidence scores** for answer quality
- **Processing time** tracking
- **Real-time answers** with source citations
- **Professional interface** for financial research



### Common Issues

1. **"API key not found"**
   - Make sure you've set up your `.env` file
   - Get API keys from [SEC API](https://sec-api.io/) and [GROQ](https://groq.com/)

2. **"No documents found"**
   - Run `python scripts/setup_data.py` to fetch filings
   - Or the system will work with sample data

3. **"Vector store error"**
   - This is normal if no data is loaded yet
   - The system will work with sample responses

### Getting Help

- Check the full [README.md] for detailed documentation
- Run `python test_system.py` to verify components
- Review the configuration in `config.py`

