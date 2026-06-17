"""
🤖 Production-Ready RAG-Based Document Question Answering System
FastAPI Application for Deployment

This file contains the standalone FastAPI server for the RAG system.
Run with: uvicorn app:app --reload --host 0.0.0.0 --port 8000
"""

import os
import json
import logging
import warnings
from pathlib import Path
from typing import List, Dict, Optional
from datetime import datetime

# Data Processing
import numpy as np

# PDF Processing
from PyPDF2 import PdfReader

# NLP and Embeddings
from sentence_transformers import SentenceTransformer
from transformers import AutoTokenizer, AutoModelForSeq2SeqLM
import torch

# Vector Database
import faiss

# LangChain
from langchain.text_splitter import RecursiveCharacterTextSplitter
from langchain.schema import Document

# FastAPI
from fastapi import FastAPI, File, UploadFile, HTTPException, Form
from fastapi.responses import JSONResponse
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
import uvicorn

# Logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

# Suppress warnings
warnings.filterwarnings('ignore')

# ===== Configuration =====
PATHS = {
    'data': './data',
    'embeddings': './embeddings',
    'indexes': './indexes',
    'models': './models'
}

for path in PATHS.values():
    Path(path).mkdir(parents=True, exist_ok=True)

CONFIG = {
    'EMBEDDING_MODEL': 'sentence-transformers/all-MiniLM-L6-v2',
    'LLM_MODEL': 'google/flan-t5-base',
    'CHUNK_SIZE': 500,
    'CHUNK_OVERLAP': 100,
    'TOP_K': 3,
    'MAX_ANSWER_LENGTH': 256,
    'BATCH_SIZE': 32,
}

# ===== Request/Response Models =====
class QueryRequest(BaseModel):
    question: str
    top_k: int = 3

class QueryResponse(BaseModel):
    question: str
    answer: str
    retrieved_chunks: List[str]
    similarity_scores: List[float]

class HealthResponse(BaseModel):
    status: str
    indexed_chunks: int
    device: str
    timestamp: str

# ===== Initialize Components =====

print("🚀 Initializing RAG System Components...")

# Device
device = "cuda" if torch.cuda.is_available() else "cpu"
logger.info(f"Using device: {device}")

# Embedding Model
print("📥 Loading embedding model...")
embedding_model = SentenceTransformer(CONFIG['EMBEDDING_MODEL'])
embedding_dim = embedding_model.get_sentence_embedding_dimension()

# LLM Model
print("📥 Loading LLM model...")
llm_tokenizer = AutoTokenizer.from_pretrained(CONFIG['LLM_MODEL'])
llm_model = AutoModelForSeq2SeqLM.from_pretrained(CONFIG['LLM_MODEL']).to(device)
llm_model.eval()

# Chunker
text_splitter = RecursiveCharacterTextSplitter(
    chunk_size=CONFIG['CHUNK_SIZE'],
    chunk_overlap=CONFIG['CHUNK_OVERLAP'],
    separators=["\n\n", "\n", ". ", " ", ""]
)

# FAISS Index
faiss_index = faiss.IndexFlatL2(embedding_dim)
indexed_chunks = []
indexed_metadata = []

print("✅ All components initialized!")

# ===== Initialize FastAPI =====

app = FastAPI(
    title="RAG Document QA System",
    description="Production-ready RAG system for document question answering",
    version="1.0.0",
    docs_url="/docs",
    redoc_url="/redoc"
)

# Add CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# ===== Events =====

@app.on_event("startup")
async def startup_event():
    logger.info("🚀 RAG API Server Starting...")
    logger.info(f"📊 Embedding Model: {CONFIG['EMBEDDING_MODEL']}")
    logger.info(f"🤖 LLM Model: {CONFIG['LLM_MODEL']}")
    logger.info(f"🖥️  Device: {device}")

@app.on_event("shutdown")
async def shutdown_event():
    logger.info("⛔ RAG API Server Shutting Down...")

# ===== Endpoints =====

@app.get("/")
async def root():
    """Root endpoint with available endpoints"""
    return {
        "message": "Welcome to RAG Document QA System",
        "version": "1.0.0",
        "endpoints": {
            "health": "GET /health - Health check",
            "upload": "POST /upload - Upload PDF",
            "query": "POST /query - Ask questions",
            "docs": "GET /docs - API documentation"
        }
    }

@app.get("/health", response_model=HealthResponse)
async def health_check():
    """Health check endpoint"""
    return HealthResponse(
        status="healthy",
        indexed_chunks=faiss_index.ntotal,
        device=device,
        timestamp=datetime.now().isoformat()
    )

@app.post("/upload")
async def upload_pdf(file: UploadFile = File(...)):
    """
    Upload PDF and add to index
    
    Returns:
        - message: Success message
        - filename: Name of uploaded file
        - chunks_created: Number of chunks created
    """
    try:
        # Save file
        contents = await file.read()
        file_path = f"{PATHS['data']}/{file.filename}"
        
        with open(file_path, 'wb') as f:
            f.write(contents)
        
        logger.info(f"📤 Uploaded file: {file.filename}")
        
        # Extract text
        full_text = ""
        with open(file_path, 'rb') as f:
            pdf_reader = PdfReader(f)
            for page_num, page in enumerate(pdf_reader.pages):
                text = page.extract_text()
                text = ' '.join(text.split())
                full_text += f"\n[Page {page_num + 1}]\n{text}"
        
        # Create document
        doc = Document(
            page_content=full_text,
            metadata={'source': file.filename}
        )
        
        # Chunk
        split_docs = text_splitter.split_documents([doc])
        chunks = [doc.page_content for doc in split_docs]
        
        # Generate embeddings
        embeddings = embedding_model.encode(
            chunks,
            batch_size=CONFIG['BATCH_SIZE'],
            convert_to_numpy=True
        )
        embeddings = embeddings.astype(np.float32)
        
        # Normalize
        faiss.normalize_L2(embeddings)
        
        # Add to index
        faiss_index.add(embeddings)
        
        # Store chunks and metadata
        for chunk in chunks:
            indexed_chunks.append(chunk)
        
        logger.info(f"✅ Created {len(chunks)} chunks from {file.filename}")
        
        return {
            "message": "PDF uploaded and indexed successfully",
            "filename": file.filename,
            "chunks_created": len(chunks),
            "total_indexed": faiss_index.ntotal
        }
    
    except Exception as e:
        logger.error(f"Error uploading file: {e}")
        raise HTTPException(status_code=400, detail=str(e))

@app.post("/query", response_model=QueryResponse)
async def query_documents(request: QueryRequest):
    """
    Query documents using RAG
    
    Args:
        - question: User's question
        - top_k: Number of chunks to retrieve (default: 3)
    
    Returns:
        - question: The question asked
        - answer: Generated answer
        - retrieved_chunks: Top-K relevant chunks
        - similarity_scores: Similarity scores (0-1)
    """
    try:
        # Validate
        if faiss_index.ntotal == 0:
            raise HTTPException(
                status_code=400,
                detail="No documents indexed. Please upload PDFs first."
            )
        
        if not request.question.strip():
            raise HTTPException(status_code=400, detail="Question cannot be empty")
        
        # Step 1: Generate query embedding
        query_embedding = embedding_model.encode(
            [request.question],
            convert_to_numpy=True
        )
        query_embedding = query_embedding.astype(np.float32)
        faiss.normalize_L2(query_embedding)
        
        # Step 2: Search FAISS
        distances, indices = faiss_index.search(query_embedding, request.top_k)
        
        # Step 3: Retrieve chunks
        retrieved_chunks = []
        similarity_scores = []
        
        for idx, distance in zip(indices[0], distances[0]):
            if int(idx) < len(indexed_chunks):
                retrieved_chunks.append(indexed_chunks[int(idx)])
                similarity = 1 / (1 + distance)
                similarity_scores.append(float(similarity))
        
        # Step 4: Build context
        context = "\n\n".join(retrieved_chunks)
        
        # Step 5: Generate answer
        prompt = f"""Context:
{context}

Question:
{request.question}

Answer only using the provided context. If the answer is not in the context, say "I don't know".

Answer:"""
        
        inputs = llm_tokenizer(
            prompt,
            return_tensors="pt",
            max_length=1024,
            truncation=True
        )
        inputs = {k: v.to(device) for k, v in inputs.items()}
        
        with torch.no_grad():
            outputs = llm_model.generate(
                inputs['input_ids'],
                attention_mask=inputs.get('attention_mask'),
                max_length=CONFIG['MAX_ANSWER_LENGTH'],
                temperature=0.7,
                do_sample=True,
                top_p=0.95,
                top_k=50,
                no_repeat_ngram_size=2
            )
        
        answer = llm_tokenizer.decode(outputs[0], skip_special_tokens=True)
        
        logger.info(f"✅ Generated answer for: {request.question}")
        
        return QueryResponse(
            question=request.question,
            answer=answer,
            retrieved_chunks=retrieved_chunks,
            similarity_scores=similarity_scores
        )
    
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error processing query: {e}")
        raise HTTPException(status_code=500, detail=str(e))

@app.get("/stats")
async def get_statistics():
    """Get system statistics"""
    return {
        "total_chunks": faiss_index.ntotal,
        "embedding_dimension": embedding_dim,
        "device": device,
        "config": CONFIG,
        "paths": PATHS
    }

# ===== Main =====

if __name__ == "__main__":
    print("\n" + "="*60)
    print("🚀 Starting RAG Document QA System API")
    print("="*60)
    print("\n📚 API Documentation: http://localhost:8000/docs")
    print("🔍 Alternative Docs: http://localhost:8000/redoc")
    print("\n💡 Usage:")
    print("   1. POST /upload - Upload PDF files")
    print("   2. POST /query - Ask questions about documents")
    print("   3. GET /health - Check system health")
    print("="*60 + "\n")
    
    uvicorn.run(
        app,
        host="0.0.0.0",
        port=8000,
        log_level="info"
    )
