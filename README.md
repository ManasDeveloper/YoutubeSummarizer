# YouTube Video Summarizer

A minimal, production-clean YouTube Video Summarizer built with **LangChain**, **Groq LLM**, and **Streamlit**.

## Features

- **Simple UI**: Enter a YouTube URL and click "Summarize"
- **Transcript Fetching**: Automatically retrieves video transcripts
- **Smart Chunking**: Splits long transcripts into manageable pieces
- **Map-Reduce Summarization**:
  - **Map**: Each chunk is summarized into bullet points
  - **Reduce**: All summaries are combined into a final concise summary
- **Concise Output**: Generates 4-8 key bullet points + 1-sentence TLDR

## Pipeline Overview

1. Extract video ID from YouTube URL
2. Fetch transcript using `youtube-transcript-api`
3. Chunk text using LangChain's `RecursiveCharacterTextSplitter` (~1500 chars/chunk)
4. Map phase: Summarize each chunk with Groq LLM
5. Reduce phase: Combine all summaries into final output
6. Display summary + TLDR in Streamlit UI

## Installation

### Quick Setup (Recommended)

Use the automated setup script to create a virtual environment and install all dependencies:

```bash
# Make the setup script executable
chmod +x setup.sh

# Run the setup script
./setup.sh
```

Then configure your API key:

```bash
# Copy the example .env file
cp .env.example .env

# Edit .env and add your Groq API key
# Get one for free at: https://console.groq.com
```

Finally, run the app:

```bash
# Activate virtual environment (if not already active)
source venv/bin/activate

# Run the Streamlit app
streamlit run app.py
```

### Manual Setup (Alternative)

If you prefer manual setup:

#### 1. Install Dependencies

```bash
pip install -r requirements.txt
```

#### 2. Set API Key

Get your free Groq API key from [https://console.groq.com](https://console.groq.com)

Set it as an environment variable:

```bash
export GROQ_API_KEY="your_groq_api_key_here"
```

Or create a `.env` file in the project root:

```
GROQ_API_KEY=your_groq_api_key_here
```

#### 3. Run the App

```bash
streamlit run app.py
```

The app will open in your browser at `http://localhost:8501`

## Usage

1. Enter a YouTube URL (e.g., `https://www.youtube.com/watch?v=dQw4w9WgXcQ`)
2. Click **"Summarize"**
3. Wait for the AI to process the transcript
4. View the TLDR and key bullet points

## Project Structure

```
.
├── app.py              # Main Streamlit application
├── config.py           # Configuration (API keys, constants)
├── requirements.txt    # Python dependencies
├── setup.sh            # Automated setup script
├── .env.example        # Environment variables template
└── README.md          # This file
```

## Configuration

Edit `config.py` to customize:

- `DEFAULT_MODEL`: Groq model (default: `mixtral-8x7b-32768`)
- `TEMPERATURE`: LLM temperature (default: `0.1` for consistency)
- `CHUNK_SIZE`: Characters per chunk (default: `1500`)
- `CHUNK_OVERLAP`: Overlap between chunks (default: `200`)

## Requirements

- Python 3.8+
- Groq API key (free tier available)
- Internet connection for API calls

## Notes

- Works only with videos that have available transcripts
- Some videos may not have transcripts (e.g., very new uploads, disabled captions)
- Uses low temperature (0.1) for deterministic, consistent output
- Processes chunks in sequence (not async) for simplicity

## License

MIT
