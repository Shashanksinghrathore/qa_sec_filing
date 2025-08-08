#!/usr/bin/env python3
"""
Utility to suppress GROQ cleanup warnings
"""
import warnings
import sys
import os
from contextlib import contextmanager

# Suppress GROQ cleanup warnings globally
warnings.filterwarnings("ignore", message="Exception ignored.*SyncHttpxClientWrapper.*")

@contextmanager
def suppress_groq_warnings():
    """Context manager to suppress GROQ warnings"""
    stderr = sys.stderr
    sys.stderr = open(os.devnull, 'w')
    try:
        yield
    finally:
        sys.stderr = stderr

def setup_groq_warning_suppression():
    """Setup global GROQ warning suppression"""
    import warnings
    warnings.filterwarnings("ignore", message="Exception ignored.*SyncHttpxClientWrapper.*")
    warnings.filterwarnings("ignore", message=".*SyncHttpxClientWrapper.*") 