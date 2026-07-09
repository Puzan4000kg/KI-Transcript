import streamlit as st
from youtube_transcript_api import YouTubeTranscriptApi
import anthropic
from docx import Document
import io
import re

def get_video_id(url):
    # Regex to extract video id from various youtube url formats
    pattern = r'(?:v=|\/)([0-9A-Za-z_-]{11}).*'
    match = re.search(pattern, url)
    if match:
        return match.group(1)
    return None

def fetch_transcript(video_id):
    try:
        api = YouTubeTranscriptApi()
        transcript_data = api.fetch(video_id).to_raw_data()
        transcript = " ".join([t['text'] for t in transcript_data])
        return transcript
    except Exception as e:
        st.error(f"Error fetching transcript: {e}")
        return None

def normalize_transcript(transcript, api_key):
    try:
        client = anthropic.Anthropic(api_key=api_key)
        prompt = f"""
        Please take the following raw YouTube transcript and normalize it. 
        Add proper syntax, punctuation, capitalization, and break it into logical paragraphs.
        Do not add any conversational filler or summary, just return the properly formatted transcript.
        
        Transcript:
        {transcript}
        """
        response = client.messages.create(
            model="claude-sonnet-5",
            max_tokens=4000,
            messages=[
                {"role": "user", "content": prompt}
            ]
        )
        
        # Extract text from the response, skipping any ThinkingBlock
        final_text = ""
        for block in response.content:
            if getattr(block, 'type', '') == 'text':
                final_text += block.text
            elif hasattr(block, 'text'):
                final_text += block.text
                
        return final_text.strip()
    except Exception as e:
        st.error(f"Error during normalization: {e}")
        return None

def create_docx(text):
    doc = Document()
    doc.add_heading('YouTube Video Transcript', 0)
    for paragraph in text.split('\n'):
        if paragraph.strip():
            doc.add_paragraph(paragraph.strip())
    
    bio = io.BytesIO()
    doc.save(bio)
    return bio.getvalue()

st.set_page_config(page_title="YouTube Transcript Extractor", layout="centered")

st.title("YouTube Transcript Extractor & Normalizer")

st.markdown("""
This tool extracts the transcript from a YouTube video and uses Anthropic's Claude AI to add proper punctuation and formatting.
""")

api_key = st.text_input("Enter your Anthropic Claude API Key:", type="password", help="Get your API key from the Anthropic Console")
youtube_url = st.text_input("Enter YouTube Video URL:", placeholder="https://www.youtube.com/watch?v=...")

if st.button("Process Transcript", type="primary"):
    if not youtube_url:
        st.warning("Please enter a YouTube URL.")
    elif not api_key:
        st.warning("Please enter an Anthropic Claude API Key.")
    else:
        video_id = get_video_id(youtube_url)
        if not video_id:
            st.error("Invalid YouTube URL. Please provide a valid URL.")
        else:
            with st.spinner("Fetching transcript..."):
                raw_transcript = fetch_transcript(video_id)
            
            if raw_transcript:
                with st.spinner("Normalizing transcript with AI (this may take a moment)..."):
                    normalized_transcript = normalize_transcript(raw_transcript, api_key)
                
                if normalized_transcript:
                    st.subheader("Normalized Transcript")
                    st.write(normalized_transcript)
                    
                    st.divider()
                    st.subheader("Download Options")
                    col1, col2, col3 = st.columns(3)
                    
                    # TXT download
                    col1.download_button(
                        label="📄 Download as TXT",
                        data=normalized_transcript,
                        file_name="transcript.txt",
                        mime="text/plain",
                        use_container_width=True
                    )
                    
                    # MD download
                    col2.download_button(
                        label="📝 Download as MD",
                        data=normalized_transcript,
                        file_name="transcript.md",
                        mime="text/markdown",
                        use_container_width=True
                    )
                    
                    # DOCX download
                    docx_data = create_docx(normalized_transcript)
                    col3.download_button(
                        label="📋 Download as DOCX",
                        data=docx_data,
                        file_name="transcript.docx",
                        mime="application/vnd.openxmlformats-officedocument.wordprocessingml.document",
                        use_container_width=True
                    )
