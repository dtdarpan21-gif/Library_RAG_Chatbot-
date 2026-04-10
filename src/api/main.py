"""Main FastAPI application with Gradio interface."""

import os
import uuid
import tempfile
from typing import List, Tuple, Optional
from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
import gradio as gr
from .routes import router as api_router
from ..agents.rag_agent import get_rag_agent
from ..utils.config import settings
from ..utils.logger import logger
from ..utils.helpers import validate_file_type, validate_file_size

# Initialize FastAPI app
app = FastAPI(
    title=settings.app_name,
    version=settings.version,
    description="Virtual RAG Chatbot - A comprehensive RAG system with Google Vertex AI"
)

# Add CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Include API routes
app.include_router(api_router, prefix="/api/v1")

# Global variables for Gradio interface
current_thread_id = None
conversation_history = []

def initialize_thread() -> str:
    """Initialize a new conversation thread."""
    global current_thread_id
    current_thread_id = str(uuid.uuid4())
    logger.info(f"Initialized new thread: {current_thread_id}")
    return current_thread_id

def upload_files(files: List[gr.File]) -> str:
    """Handle file uploads in Gradio interface."""
    try:
        if not files:
            return "❌ No files uploaded"
        
        agent = get_rag_agent()
        file_paths = []
        processed_info = []
        
        # Validate and collect file paths
        for file in files:
            if file is None:
                continue
                
            file_path = file.name
            filename = os.path.basename(file_path)
            
            if not validate_file_type(filename):
                return f"❌ Unsupported file type: {filename}"
            
            if not validate_file_size(file_path):
                return f"❌ File too large: {filename}"
            
            file_paths.append(file_path)
            file_size_mb = round(os.path.getsize(file_path) / (1024 * 1024), 2)
            processed_info.append(f"📄 {filename} ({file_size_mb}MB)")
        
        if not file_paths:
            return "❌ No valid files to process"
        
        # Process documents
        result = agent.process_documents(file_paths)
        
        # Format response
        response_lines = [
            f"📁 **Upload Summary:**",
            f"✅ **Processed:** {len(result['processed_files'])} files",
            f"📝 **Total chunks:** {result['total_chunks']}",
            ""
        ]
        
        if result['processed_files']:
            response_lines.append("**Successfully processed:**")
            for file_info in result['processed_files']:
                filename = os.path.basename(file_info['file_path'])
                response_lines.append(f"• {filename} ({file_info['chunks']} chunks)")
        
        if result['failed_files']:
            response_lines.append("\n**Failed files:**")
            for file_info in result['failed_files']:
                filename = os.path.basename(file_info['file_path'])
                response_lines.append(f"• {filename}: {file_info['error']}")
        
        if result['errors']:
            response_lines.append("\n**Errors:**")
            for error in result['errors']:
                response_lines.append(f"• {error}")
        
        return "\n".join(response_lines)
        
    except Exception as e:
        logger.error(f"Error in upload_files: {e}")
        return f"❌ Error uploading files: {str(e)}"

def chat_with_documents(message: str, history: List[Tuple[str, str]]) -> Tuple[str, List[Tuple[str, str]]]:
    """Handle chat interactions in Gradio interface."""
    try:
        global current_thread_id
        
        if not message.strip():
            return "", history
        
        # Initialize thread if needed
        if current_thread_id is None:
            current_thread_id = initialize_thread()
        
        agent = get_rag_agent()
        
        # Query the agent
        result = agent.query(
            question=message,
            thread_id=current_thread_id,
            include_sources=True,
            max_sources=3
        )
        
        response = result['response']
        
        # Add confidence and source info if available
        if result.get('confidence') is not None:
            confidence = result['confidence']
            if confidence < 0.7:
                response += f"\n\n*Confidence: {confidence:.1%}*"
        
        # Add to history
        history.append((message, response))
        
        return "", history
        
    except Exception as e:
        logger.error(f"Error in chat_with_documents: {e}")
        error_msg = f"❌ Sorry, I encountered an error: {str(e)}"
        history.append((message, error_msg))
        return "", history

def clear_conversation() -> Tuple[List[Tuple[str, str]], str]:
    """Clear the conversation history."""
    global current_thread_id, conversation_history
    
    try:
        if current_thread_id:
            agent = get_rag_agent()
            agent.clear_conversation(current_thread_id)
        
        current_thread_id = None
        conversation_history = []
        
        return [], "🔄 Conversation cleared. Start a new conversation!"
        
    except Exception as e:
        logger.error(f"Error clearing conversation: {e}")
        return [], f"❌ Error clearing conversation: {str(e)}"

def get_system_info() -> str:
    """Get system status information."""
    try:
        agent = get_rag_agent()
        status = agent.get_system_status()
        
        info_lines = [
            f"🤖 **{settings.app_name} v{settings.version}**",
            f"🔧 **Status:** {status.get('status', 'Unknown')}",
            "",
            "📊 **Vector Store:**",
            f"• Documents: {status.get('vector_store', {}).get('document_count', 'Unknown')}",
            f"• Collection: {status.get('vector_store', {}).get('collection_name', 'Unknown')}",
            "",
            "🧠 **Memory:**",
            f"• Active conversations: {status.get('memory', {}).get('total_conversations', 'Unknown')}",
            f"• Total messages: {status.get('memory', {}).get('total_messages', 'Unknown')}",
            "",
            "⚙️ **Configuration:**",
            f"• Model: {status.get('settings', {}).get('model_name', 'Unknown')}",
            f"• Embedding model: {status.get('settings', {}).get('embedding_model', 'Unknown')}",
            f"• Max context: {status.get('settings', {}).get('max_context_length', 'Unknown')} tokens",
            f"• Chunk size: {status.get('settings', {}).get('chunk_size', 'Unknown')} chars"
        ]
        
        return "\n".join(info_lines)
        
    except Exception as e:
        logger.error(f"Error getting system info: {e}")
        return f"❌ Error getting system info: {str(e)}"

# Create Gradio interface
def create_gradio_interface():
    """Create the Gradio interface."""
    
    with gr.Blocks(
        title=settings.app_name,
        theme=gr.themes.Soft(),
        css="""
        .gradio-container {
            max-width: 1200px;
            margin: auto;
        }
        .upload-area {
            border: 2px dashed #ccc;
            border-radius: 10px;
            padding: 20px;
            text-align: center;
        }
        """
    ) as demo:
        
        gr.Markdown(f"""
        # 🤖 {settings.app_name}
        
        Upload PDF documents and ask questions about their content. The system uses Google Vertex AI 
        for embeddings and text generation, with built-in memory and hallucination prevention.
        
        **Features:**
        - 📄 Support for PDF, DOCX, TXT, and MD files
        - 🧠 Conversation memory and context following
        - 🛡️ Hallucination detection and prevention
        - 🔍 Source citations and confidence scores
        """)
        
        with gr.Tabs():
            # Chat Tab
            with gr.Tab("💬 Chat"):
                with gr.Row():
                    with gr.Column(scale=2):
                        chatbot = gr.Chatbot(
                            label="Conversation",
                            height=400,
                            bubble_full_width=False
                        )
                        
                        with gr.Row():
                            msg_textbox = gr.Textbox(
                                placeholder="Ask a question about your documents...",
                                container=False,
                                scale=4
                            )
                            send_btn = gr.Button("Send", variant="primary", scale=1)
                        
                        with gr.Row():
                            clear_btn = gr.Button("🔄 Clear Conversation", variant="secondary")
                    
                    with gr.Column(scale=1):
                        gr.Markdown("### 📋 Instructions")
                        gr.Markdown("""
                        1. **Upload documents** in the Upload tab first
                        2. **Ask questions** about the content
                        3. The AI will provide answers with source citations
                        4. Use **Clear Conversation** to start over
                        """)
                        
                        status_info = gr.Textbox(
                            label="System Status",
                            value="Ready to chat!",
                            interactive=False,
                            max_lines=3
                        )
            
            # Upload Tab
            with gr.Tab("📤 Upload Documents"):
                with gr.Row():
                    with gr.Column():
                        gr.Markdown("""
                        ### Upload Your Documents
                        
                        Supported formats: PDF, DOCX, TXT, MD
                        Maximum file size: 10MB per file
                        """)
                        
                        file_upload = gr.Files(
                            label="Select Files",
                            file_types=[".pdf", ".docx", ".txt", ".md"],
                            file_count="multiple"
                        )
                        
                        upload_btn = gr.Button("📤 Upload and Process", variant="primary")
                        
                        upload_status = gr.Textbox(
                            label="Upload Status",
                            placeholder="Upload status will appear here...",
                            interactive=False,
                            max_lines=10
                        )
            
            # System Info Tab
            with gr.Tab("ℹ️ System Info"):
                with gr.Column():
                    gr.Markdown("### System Information")
                    
                    info_btn = gr.Button("🔄 Refresh Info", variant="secondary")
                    
                    system_info = gr.Textbox(
                        label="System Status",
                        value=get_system_info(),
                        interactive=False,
                        max_lines=20
                    )
        
        # Event handlers
        msg_textbox.submit(
            chat_with_documents,
            [msg_textbox, chatbot],
            [msg_textbox, chatbot]
        )
        
        send_btn.click(
            chat_with_documents,
            [msg_textbox, chatbot],
            [msg_textbox, chatbot]
        )
        
        clear_btn.click(
            clear_conversation,
            [],
            [chatbot, status_info]
        )
        
        upload_btn.click(
            upload_files,
            [file_upload],
            [upload_status]
        )
        
        info_btn.click(
            get_system_info,
            [],
            [system_info]
        )
    
    return demo

# Mount Gradio interface
try:
    gradio_app = create_gradio_interface()
    
    # Mount Gradio app
    app = gr.mount_gradio_app(app, gradio_app, path="/")
    
    logger.info("Gradio interface mounted successfully")
    
except Exception as e:
    logger.error(f"Failed to mount Gradio interface: {e}")
    
    # Fallback: basic FastAPI routes only
    @app.get("/")
    async def root():
        return {
            "message": f"Welcome to {settings.app_name}",
            "version": settings.version,
            "docs": "/docs",
            "api": "/api/v1"
        }

# Startup event
@app.on_event("startup")
async def startup_event():
    """Initialize the application."""
    logger.info(f"Starting {settings.app_name} v{settings.version}")
    logger.info(f"Debug mode: {settings.debug}")
    
    # Initialize RAG agent (this will set up all components)
    try:
        agent = get_rag_agent()
        status = agent.get_system_status()
        logger.info(f"RAG agent initialized successfully. Status: {status.get('status')}")
    except Exception as e:
        logger.error(f"Failed to initialize RAG agent: {e}")

# Shutdown event
@app.on_event("shutdown")
async def shutdown_event():
    """Clean up on shutdown."""
    logger.info("Shutting down application")

if __name__ == "__main__":
    import uvicorn
    
    # Run the application
    uvicorn.run(
        "src.api.main:app",
        host=settings.gradio_server_name,
        port=settings.gradio_server_port,
        reload=settings.debug,
        log_level=settings.log_level.lower()
    )
