"""
YouTube Video Summarizer using LangChain + Groq LLM + Streamlit.
Fetches transcript, chunks text, and performs map-reduce summarization.
"""

import streamlit as st
import json
import re
from youtube_transcript_api import YouTubeTranscriptApi
from langchain_groq import ChatGroq
from langchain_core.prompts import PromptTemplate
from langchain_text_splitters import RecursiveCharacterTextSplitter
from langchain_core.messages import HumanMessage

import config


def extract_video_id(url: str) -> str:
    """Extract YouTube video ID from URL."""
    patterns = [
        r'(?:youtube\.com\/watch\?v=)([^&]+)',
        r'(?:youtu\.be\/)([^?]+)',
        r'(?:youtube\.com\/embed\/)([^?]+)',
    ]

    for pattern in patterns:
        match = re.search(pattern, url)
        if match:
            return match.group(1)

    raise ValueError("Invalid YouTube URL. Please check the format.")


def get_transcript(video_id: str) -> str:
    """Fetch transcript for a YouTube video."""
    try:
        api = YouTubeTranscriptApi()
        fetched_transcript = api.fetch(video_id, languages=['en'])
        # Use .text attribute instead of dictionary access
        transcript = " ".join([snippet.text for snippet in fetched_transcript])
        return transcript
    except Exception as e:
        raise Exception(f"Failed to fetch transcript: {str(e)}")


def chunk_text(text: str) -> list:
    """Split text into manageable chunks."""
    text_splitter = RecursiveCharacterTextSplitter(
        chunk_size=config.CHUNK_SIZE,
        chunk_overlap=config.CHUNK_OVERLAP,
        length_function=len,
    )
    chunks = text_splitter.split_text(text)
    return chunks


def map_summarize_chunk(llm: ChatGroq, chunk: str) -> dict:
    """Summarize a single chunk into bullet points and TLDR."""
    map_prompt = PromptTemplate(
        input_variables=["text"],
        template="""Summarize the following text into 3-6 crisp bullet points. Keep them factual and concise.
Also generate a 1-sentence TLDR.

Text: {text}

Return your response as valid JSON in this exact format:
{{"bullets": ["point 1", "point 2", ...], "tldr": "one sentence summary"}}

JSON Response:"""
    )

    prompt_text = map_prompt.format(text=chunk)
    response = llm.invoke([HumanMessage(content=prompt_text)])

    # Parse JSON response
    try:
        result = json.loads(response.content)
        return result
    except json.JSONDecodeError:
        # Fallback if JSON parsing fails
        return {"bullets": [response.content], "tldr": response.content}


def reduce_summaries(llm: ChatGroq, all_summaries: list) -> dict:
    """Combine all chunk summaries into final summary."""
    # Combine all bullets from chunks
    all_bullets = []
    all_tldrs = []

    for summary in all_summaries:
        all_bullets.extend(summary.get("bullets", []))
        all_tldrs.append(summary.get("tldr", ""))

    bullets_text = "\n".join([f"- {bullet}" for bullet in all_bullets])
    tldrs_text = "\n".join(all_tldrs)

    reduce_prompt = PromptTemplate(
        input_variables=["bullets", "tldrs"],
        template="""Combine the following bullet points into a final deduplicated summary of 4-8 bullets.
Also create one concise TLDR sentence that captures the essence of the entire video.

Bullet Points:
{bullets}

Individual TLDRs:
{tldrs}

Return your response as valid JSON in this exact format:
{{"bullets": ["point 1", "point 2", ...], "tldr": "one sentence summary"}}

JSON Response:"""
    )

    prompt_text = reduce_prompt.format(bullets=bullets_text, tldrs=tldrs_text)
    response = llm.invoke([HumanMessage(content=prompt_text)])

    # Parse JSON response
    try:
        result = json.loads(response.content)
        return result
    except json.JSONDecodeError:
        # Fallback if JSON parsing fails
        return {
            "bullets": all_bullets[:8],  # Take first 8 bullets
            "tldr": all_tldrs[0] if all_tldrs else "Summary unavailable"
        }


def summarize_video(url: str) -> dict:
    """Main pipeline: extract transcript, chunk, map-reduce summarize."""
    # Validate API key
    if not config.GROQ_API_KEY:
        raise ValueError("GROQ_API_KEY not set. Please set it in your environment.")

    # Initialize LLM
    llm = ChatGroq(
        model=config.DEFAULT_MODEL,
        temperature=config.TEMPERATURE,
        groq_api_key=config.GROQ_API_KEY
    )

    # Step 1: Extract video ID
    video_id = extract_video_id(url)

    # Step 2: Fetch transcript
    transcript = get_transcript(video_id)

    # Step 3: Chunk text
    chunks = chunk_text(transcript)

    # Step 4: Map phase - summarize each chunk
    chunk_summaries = []
    for i, chunk in enumerate(chunks):
        summary = map_summarize_chunk(llm, chunk)
        chunk_summaries.append(summary)

    # Step 5: Reduce phase - combine summaries
    final_summary = reduce_summaries(llm, chunk_summaries)

    return {
        "video_id": video_id,
        "chunks_processed": len(chunks),
        "summary": final_summary
    }


def main():
    """Streamlit UI for YouTube Video Summarizer."""
    st.set_page_config(page_title="YouTube Summarizer", page_icon="🎥")

    st.title("🎥 YouTube Video Summarizer")
    st.markdown("Enter a YouTube URL to get a concise AI-generated summary.")

    # Input field
    youtube_url = st.text_input(
        "YouTube URL:",
        placeholder="https://www.youtube.com/watch?v=..."
    )

    # Summarize button
    if st.button("Summarize", type="primary"):
        if not youtube_url:
            st.error("Please enter a YouTube URL.")
            return

        try:
            with st.spinner("Fetching transcript and generating summary..."):
                result = summarize_video(youtube_url)

            # Display results
            st.success("✅ Summary generated successfully!")

            st.subheader("📊 Video Summary")
            st.info(f"Processed {result['chunks_processed']} text chunks")

            # Display TLDR
            st.markdown("### 🎯 TLDR")
            st.markdown(f"**{result['summary']['tldr']}**")

            # Display bullet points
            st.markdown("### 📝 Key Points")
            for bullet in result['summary']['bullets']:
                st.markdown(f"- {bullet}")

        except ValueError as e:
            st.error(f"❌ Configuration Error: {str(e)}")
        except Exception as e:
            st.error(f"❌ Error: {str(e)}")


if __name__ == "__main__":
    main()
