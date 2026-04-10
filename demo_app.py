"""Simplified demo version of the RAG chatbot that can run without Google Cloud dependencies."""

import os
from fastapi import FastAPI, HTTPException
from fastapi.responses import HTMLResponse
from pydantic import BaseModel
from typing import List, Optional
import uvicorn

# Simple models
class QueryRequest(BaseModel):
    question: str
    thread_id: Optional[str] = None

class QueryResponse(BaseModel):
    response: str
    thread_id: str
    confidence: float = 0.8

# Create FastAPI app
app = FastAPI(
    title="Virtual RAG Chatbot Demo",
    version="1.0.0",
    description="Simplified demo version of the Virtual RAG chatbot"
)

# Simple in-memory storage
conversations = {}
documents = []

@app.get("/", response_class=HTMLResponse)
async def root():
    """Serve a simple HTML interface."""
    html_content = """
    <!DOCTYPE html>
    <html>
    <head>
        <title>Virtual RAG Chatbot Demo</title>
        <style>
            body { font-family: Arial, sans-serif; max-width: 800px; margin: 0 auto; padding: 20px; }
            .chat-container { border: 1px solid #ccc; height: 400px; overflow-y: auto; padding: 10px; margin: 10px 0; }
            .message { margin: 10px 0; padding: 10px; border-radius: 5px; }
            .user { background-color: #e3f2fd; text-align: right; }
            .assistant { background-color: #f5f5f5; }
            input[type="text"] { width: 70%; padding: 10px; }
            button { padding: 10px 20px; background-color: #2196f3; color: white; border: none; cursor: pointer; }
            button:hover { background-color: #1976d2; }
            .upload-area { border: 2px dashed #ccc; padding: 20px; margin: 10px 0; text-align: center; }
        </style>
    </head>
    <body>
        <h1>Virtual RAG Chatbot Demo</h1>
        <p>This is a simplified demo version of the RAG chatbot. The full version requires Google Cloud setup.</p>
        
        <div class="upload-area">
            <h3>📄 Document Upload</h3>
            <p>In the full version, you can upload PDF, DOCX, TXT, and MD files here.</p>
            <input type="file" id="fileInput" multiple accept=".pdf,.docx,.txt,.md" disabled>
            <button onclick="uploadFiles()" disabled>Upload Documents</button>
        </div>
        
        <div class="chat-container" id="chatContainer">
            <div class="message assistant">
                <strong>Assistant:</strong> Hello! I'm a RAG chatbot demo. In the full version, I can answer questions about uploaded documents using Google Vertex AI. For now, I can provide basic responses.
            </div>
        </div>
        
        <div>
            <input type="text" id="messageInput" placeholder="Ask a question..." onkeypress="handleKeyPress(event)">
            <button onclick="sendMessage()">Send</button>
        </div>
        
        <div style="margin-top: 20px;">
            <h3>🔧 System Status</h3>
            <p><strong>Status:</strong> Demo Mode</p>
            <p><strong>Features Available:</strong> Basic chat interface</p>
            <p><strong>Features Disabled:</strong> Document processing, Vector search, Google Vertex AI</p>
        </div>
        
        <script>
            function handleKeyPress(event) {
                if (event.key === 'Enter') {
                    sendMessage();
                }
            }
            
            async function sendMessage() {
                const input = document.getElementById('messageInput');
                const message = input.value.trim();
                if (!message) return;
                
                // Add user message to chat
                addMessage('user', message);
                input.value = '';
                
                try {
                    const response = await fetch('/api/query', {
                        method: 'POST',
                        headers: { 'Content-Type': 'application/json' },
                        body: JSON.stringify({ question: message })
                    });
                    
                    const data = await response.json();
                    addMessage('assistant', data.response);
                } catch (error) {
                    addMessage('assistant', 'Sorry, I encountered an error: ' + error.message);
                }
            }
            
            function addMessage(role, content) {
                const container = document.getElementById('chatContainer');
                const messageDiv = document.createElement('div');
                messageDiv.className = `message ${role}`;
                messageDiv.innerHTML = `<strong>${role === 'user' ? 'You' : 'Assistant'}:</strong> ${content}`;
                container.appendChild(messageDiv);
                container.scrollTop = container.scrollHeight;
            }
            
            function uploadFiles() {
                alert('Document upload is disabled in demo mode. The full version supports PDF, DOCX, TXT, and MD files.');
            }
        </script>
    </body>
    </html>
    """
    return html_content

@app.post("/api/query", response_model=QueryResponse)
async def query_demo(request: QueryRequest):
    """Handle demo queries with simple responses."""
    question = request.question.lower()
    
    # Simple demo responses
    if "hello" in question or "hi" in question:
        response = "Hello! I'm a RAG chatbot demo. In the full version, I can answer questions about your uploaded documents using Google Vertex AI and ChromaDB for vector search."
    elif "upload" in question or "document" in question:
        response = "In the full version, you can upload PDF, DOCX, TXT, and MD files. I would process them, create embeddings, and store them in ChromaDB for semantic search."
    elif "how" in question and "work" in question:
        response = "The full RAG system works by: 1) Processing uploaded documents, 2) Creating embeddings using Google Vertex AI, 3) Storing in ChromaDB vector database, 4) Retrieving relevant context for queries, 5) Generating responses with hallucination prevention."
    elif "feature" in question:
        response = "Full features include: Multi-format document support, Conversation memory, Hallucination prevention, Source citations, Confidence scoring, Cloud deployment, and comprehensive API endpoints."
    elif "google" in question or "vertex" in question:
        response = "The full version uses Google Vertex AI for both embeddings (text-embedding-004) and text generation (gemini-2.0-flash-001). It requires Google Cloud Platform setup and credentials."
    elif "chromadb" in question or "vector" in question:
        response = "ChromaDB is used as the vector database for storing document embeddings and performing similarity search. It enables semantic search across your document collection."
    else:
        response = f"This is a demo response to: '{request.question}'. The full version would search through uploaded documents and provide contextual answers using RAG (Retrieval-Augmented Generation)."
    
    return QueryResponse(
        response=response,
        thread_id=request.thread_id or "demo-thread",
        confidence=0.8
    )

@app.get("/api/health")
async def health_check():
    """Health check endpoint."""
    return {
        "status": "demo",
        "message": "RAG Chatbot Demo is running",
        "features": {
            "document_upload": "disabled",
            "vector_search": "disabled", 
            "google_vertex_ai": "disabled",
            "basic_chat": "enabled"
        }
    }

@app.get("/api/status")
async def get_status():
    """System status endpoint."""
    return {
        "status": "demo",
        "mode": "simplified_demo",
        "documents": len(documents),
        "conversations": len(conversations),
        "message": "This is a demo version. Full features require Google Cloud setup."
    }

if __name__ == "__main__":
    print("Starting RAG Chatbot Demo...")
    print("This is a simplified demo version")
    print("Open http://localhost:8080 in your browser")
    print("Full features require Google Cloud Platform setup")
    
    uvicorn.run(
        "demo_app:app",
        host="0.0.0.0",
        port=8080,
        reload=True
    )