# Contributing to SEC Filing QA System

Thank you for your interest in contributing to the SEC Filing QA System! This document provides guidelines for contributing to the project.

## Development Setup

### Prerequisites
- Python 3.8+
- Conda or virtual environment
- Git

### Local Development Setup

1. **Clone the repository**
   ```bash
   git clone <repository-url>
   cd qa_sec_filing
   ```

2. **Create and activate conda environment**
   ```bash
   conda create -n qa_sec python=3.10
   conda activate qa_sec
   ```

3. **Install dependencies**
   ```bash
   pip install -r requirements.txt
   ```

4. **Set up environment variables**
   ```bash
   cp .env.example .env
   # Edit .env with your API keys
   ```

## Code Style Guidelines

### Python Code Style
- Follow PEP 8 guidelines
- Use type hints where appropriate
- Write docstrings for all functions and classes
- Keep functions focused and single-purpose

### File Organization
- Keep related functionality in the same module
- Use clear, descriptive file names
- Organize imports: standard library, third-party, local

### Testing
- Write tests for new functionality
- Ensure all tests pass before submitting PR
- Use descriptive test names

## Pull Request Process

1. **Fork the repository**
2. **Create a feature branch**
   ```bash
   git checkout -b feature/your-feature-name
   ```
3. **Make your changes**
4. **Add tests** for new functionality
5. **Run existing tests**
   ```bash
   python -m pytest tests/
   ```
6. **Update documentation** if needed
7. **Submit a pull request**

## Project Structure

```
qa_sec_filing/
├── app.py                 # Streamlit web application
├── config.py             # Configuration settings
├── src/                  # Source code
│   ├── data_ingestion.py
│   ├── document_processing.py
│   ├── vector_store.py
│   ├── question_processing.py
│   ├── answer_generation.py
│   └── qa_system.py
├── scripts/              # Utility scripts
├── tests/                # Test files
├── data/                 # Data storage
└── docs/                 # Documentation
```

## Adding New Features

### Data Sources
- Follow the existing pattern in `src/data_ingestion.py`
- Add proper error handling
- Include rate limiting for API calls

### Vector Store Enhancements
- Extend `src/vector_store.py` for new search methods
- Maintain backward compatibility
- Add tests for new functionality

### UI Improvements
- Follow Streamlit best practices
- Maintain responsive design
- Add proper error handling

## Reporting Issues

When reporting issues, please include:
- Clear description of the problem
- Steps to reproduce
- Expected vs actual behavior
- Environment details (OS, Python version, etc.)

## Code Review Guidelines

- Review for functionality and correctness
- Check for security implications
- Ensure proper error handling
- Verify documentation updates
- Test the changes locally

## Release Process

1. Update version in `config.py`
2. Update `CHANGELOG.md`
3. Create release notes
4. Tag the release

## Questions?

If you have questions about contributing, please:
1. Check the existing documentation
2. Search existing issues
3. Create a new issue for discussion

Thank you for contributing to the SEC Filing QA System! 