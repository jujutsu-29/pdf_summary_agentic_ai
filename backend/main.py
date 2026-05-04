import os
import json
import numpy as np
import faiss
from fastapi import FastAPI, UploadFile, File, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from pypdf import PdfReader
from sentence_transformers import SentenceTransformer
import uvicorn
import traceback
from dotenv import load_dotenv

from llm_provider import get_llm_provider

load_dotenv() # Load environment variables from .env file

app = FastAPI(title="PDF Chat API")

# Enable CORS for Next.js frontend
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Configuration
EMBEDDING_MODEL = "nomic-ai/nomic-embed-text-v1.5"
INDEX_FILE = "faiss_index.bin"
CHUNKS_FILE = "chunks.json"

# Load the embedding model (this will download it on first run)
# We add trust_remote_code=True if nomic requires it, standard sentence-transformers handles it.
print(f"Loading embedding model: {EMBEDDING_MODEL}...")
embedder = SentenceTransformer(EMBEDDING_MODEL, trust_remote_code=True)
print("Embedding model loaded.")

def chunk_text(text: str, chunk_size: int = 1000, overlap: int = 200) -> list[str]:
    chunks = []
    start = 0
    while start < len(text):
        end = min(start + chunk_size, len(text))
        chunks.append(text[start:end])
        if end == len(text):
            break
        start = end - overlap
    return chunks

class AskRequest(BaseModel):
    question: str

@app.post("/upload-pdf")
async def upload_pdf(file: UploadFile = File(...)):
    if not file.filename.endswith('.pdf'):
        raise HTTPException(status_code=400, detail="Only PDF files are allowed.")
    
    # Extract text
    try:
        pdf_reader = PdfReader(file.file)
        text = ""
        for page in pdf_reader.pages:
            page_text = page.extract_text()
            if page_text:
                text += page_text + "\n"
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error reading PDF: {str(e)}")

    if not text.strip():
        raise HTTPException(status_code=400, detail="No readable text found in PDF.")

    # Chunk text
    chunks = chunk_text(text)
    
    # Embed chunks
    try:
        # nomic-embed-text-v1.5 expects a specific prefix for queries vs documents, 
        # but sentence-transformers abstracts some of this. For simplicity, we just encode.
        embeddings = embedder.encode(chunks, normalize_embeddings=True)
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error embedding text: {str(e)}")

    # Create FAISS index
    dimension = embeddings.shape[1]
    index = faiss.IndexFlatIP(dimension) # Inner product since normalized
    index.add(np.array(embeddings).astype('float32'))

    # Save to disk
    faiss.write_index(index, INDEX_FILE)
    with open(CHUNKS_FILE, "w", encoding="utf-8") as f:
        json.dump(chunks, f)

    return {"message": "PDF processed successfully", "num_chunks": len(chunks)}

@app.post("/ask")
async def ask_question(request: AskRequest):
    if not os.path.exists(INDEX_FILE) or not os.path.exists(CHUNKS_FILE):
        raise HTTPException(status_code=400, detail="No PDF has been uploaded yet.")

    # Load FAISS and chunks
    index = faiss.read_index(INDEX_FILE)
    with open(CHUNKS_FILE, "r", encoding="utf-8") as f:
        chunks = json.load(f)

    # Embed question (using search_query prefix if required by nomic, but simple encode works for generic use)
    question_embedding = embedder.encode([request.question], normalize_embeddings=True)
    
    # Search
    k = 3 # top 3 chunks
    distances, indices = index.search(np.array(question_embedding).astype('float32'), k)
    
    # Retrieve relevant text
    relevant_chunks = [chunks[i] for i in indices[0] if i < len(chunks)]
    context = "\n\n---\n\n".join(relevant_chunks)

    # Prepare prompt for LLM
    system_prompt = "You are a concise assistant. Use ONLY the provided context to answer the user's question directly and concisely. If the answer is not in the context, state 'I cannot answer this question based on the provided context.' Do NOT include any preambles, apologies, or conversational filler. Do NOT explain your reasoning or thought process."
    prompt = f"Context:\n{context}\n\nQuestion: {request.question}"

    # Get LLM Provider and generate answer
    try:
        provider = get_llm_provider()
        answer = provider.generate_answer(prompt, system_prompt)
    except Exception as e:
        traceback.print_exc() # Print full traceback to console
        raise HTTPException(status_code=500, detail=f"LLM Error: {type(e).__name__}: {e.args}")

    return {
        "answer": answer,
        "sources": relevant_chunks
    }

if __name__ == "__main__":
    uvicorn.run(app, host="0.0.0.0", port=8000)
