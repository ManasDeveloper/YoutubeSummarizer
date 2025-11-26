"""
Configuration module for YouTube Summarizer.
Loads environment variables and defines constants.
"""

import os
from dotenv import load_dotenv

# Load environment variables from .env file if present
load_dotenv()

# Groq API Key
GROQ_API_KEY = os.getenv("GROQ_API_KEY")

# Model configuration
DEFAULT_MODEL = "llama-3.3-70b-versatile"  # Fast and reliable
TEMPERATURE = 0.1  # Low temperature for consistent output

# Text chunking configuration
CHUNK_SIZE = 1500
CHUNK_OVERLAP = 200
