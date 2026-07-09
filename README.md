# YouTube Transcript Extractor

A Streamlit web application that extracts transcripts from YouTube videos and intelligently normalizes the text (adding punctuation, proper capitalization, and paragraphs) using Anthropic's Claude AI.

## Features
- Extracts raw closed captions from any YouTube URL.
- Uses Anthropic's Claude AI to normalize raw text.
- Export options: `.txt`, `.md`, and `.docx`.

## Local Setup
1. Clone this repository.
2. Install the requirements:
   ```bash
   pip install -r requirements.txt
   ```
3. Run the app:
   ```bash
   streamlit run app.py
   ```

## Deployment on Streamlit Community Cloud
To host this app on Streamlit Community Cloud:
1. Push this repository to a public or private GitHub repository.
2. Log into [Streamlit Community Cloud](https://share.streamlit.io/).
3. Click **"New app"**.
4. Select your GitHub repository, the branch, and set the Main file path to `app.py`.
5. Click **"Deploy!"**
*(Note: Streamlit Community Cloud automatically detects the `requirements.txt` file and installs the dependencies.)*
