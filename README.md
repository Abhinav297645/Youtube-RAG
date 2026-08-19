# YouTube RAG

A small Flask app that turns a YouTube transcript into a local Chroma vector store and lets you chat with it using Gemini.

## Setup

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
Copy-Item .env.example .env
```

Add your Gemini API key to `.env`:

```env
GOOGLE_API_KEY=your_gemini_api_key_here
```

## Run

```powershell
python app.py
```

Open `http://127.0.0.1:5000`, paste a YouTube URL, wait for processing, then ask questions about the video.

## Routes

- `/` - paste a YouTube link
- `/process` - fetch transcript, chunk it, and store embeddings
- `/chat` - chat interface
- `/ask` - JSON question endpoint
- `/reset` - clear the current session
