"""Configuration management for RAG Chatbot."""

import os
from pathlib import Path
from typing import List

# Simple configuration using environment variables with fallbacks
class Settings:
    """Simple settings class using environment variables."""
    
    def __init__(self):
        # Google Cloud Settings
        self.project_id = os.getenv("PROJECT_ID", "test-project")
        self.location = os.getenv("LOCATION", "us-central1")
        self.google_application_credentials = os.getenv("GOOGLE_APPLICATION_CREDENTIALS")
        
        # Vertex AI Settings
        self.model_name = os.getenv("MODEL_NAME", "gemini-2.0-flash-001")
        self.embedding_model = os.getenv("EMBEDDING_MODEL", "text-embedding-004")
        
        # Vector Database Settings
        self.vector_db_type = os.getenv("VECTOR_DB_TYPE", "chroma")
        self.chroma_persist_directory = os.getenv("CHROMA_PERSIST_DIRECTORY", "./data/vectordb")
        
        # Application Settings
        self.app_name = os.getenv("APP_NAME", "Virtual RAG Chatbot")
        self.version = os.getenv("VERSION", "1.0.0")
        self.debug = os.getenv("DEBUG", "False").lower() == "true"
        self.log_level = os.getenv("LOG_LEVEL", "INFO")
        
        # Gradio Settings
        self.gradio_server_name = os.getenv("GRADIO_SERVER_NAME", "0.0.0.0")
        self.gradio_server_port = int(os.getenv("GRADIO_SERVER_PORT", "7860"))
        self.gradio_share = os.getenv("GRADIO_SHARE", "False").lower() == "true"
        
        # Security Settings
        self.allowed_file_types = ["pdf", "txt", "docx", "md"]
        self.max_file_size_mb = int(os.getenv("MAX_FILE_SIZE_MB", "10"))
        self.max_context_length = int(os.getenv("MAX_CONTEXT_LENGTH", "8000"))
        
        # RAG Settings
        self.chunk_size = int(os.getenv("CHUNK_SIZE", "4000"))
        self.chunk_overlap = int(os.getenv("CHUNK_OVERLAP", "200"))
        self.similarity_top_k = int(os.getenv("SIMILARITY_TOP_K", "5"))

def setup_directories():
    """Create necessary directories if they don't exist."""
    directories = [
        "data/uploads",
        "data/vectordb", 
        "logs"
    ]
    
    for directory in directories:
        Path(directory).mkdir(parents=True, exist_ok=True)

# Global settings instance
settings = Settings()
setup_directories()
