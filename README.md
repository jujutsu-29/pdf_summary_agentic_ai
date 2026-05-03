# Full-Stack PDF Chat App

A simple, production-minded PDF Chat application built with Next.js, FastAPI, and FAISS. It supports using open-source LLMs through the Groq API or the Gemini API via an Adapter Pattern.

## Features
- **Frontend**: Next.js with vanilla CSS (Premium aesthetic, responsive design, fluid animations)
- **Backend**: FastAPI with robust endpoints
- **RAG Engine**: FAISS for fast similarity search
- **Embeddings**: `sentence-transformers` using `nomic-ai/nomic-embed-text-v1.5`
- **LLM Provider**: Adapter Pattern for Groq (`llama-3.1-8b-instant`) and Gemini (`gemini-1.5-flash`)

## Getting Started

### 1. Setup Backend

1. Navigate to the backend directory:
   ```bash
   cd backend
   ```
2. Set up the virtual environment (should already be done, but just in case):
   ```bash
   python -m venv venv
   .\venv\Scripts\activate
   pip install -r requirements.txt
   ```
3. Copy `.env.example` to `.env` and fill in your API keys:
   ```bash
   cp .env.example .env
   ```
   *Edit `.env` to set `LLM_PROVIDER=groq` and provide your `GROQ_API_KEY` (or use `gemini`).*
4. Run the backend server:
   ```bash
   uvicorn main:app --reload --host 0.0.0.0 --port 8000
   ```
   *Note: On the first run, the embedding model will be downloaded automatically.*

### 2. Setup Frontend

1. Navigate to the frontend directory:
   ```bash
   cd frontend
   ```
2. Install dependencies (should already be done):
   ```bash
   npm install
   ```
3. Run the development server:
   ```bash
   npm run dev
   ```

### 3. Usage

1. Open your browser to [http://localhost:3000](http://localhost:3000).
2. Upload a PDF file. Wait for the processing to finish.
3. Once processed, the UI will transition to the chat interface. Ask questions about your PDF!
