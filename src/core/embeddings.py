"""Google Vertex AI embeddings client."""

from typing import List, Optional
from langchain_google_vertexai import VertexAIEmbeddings
from google.cloud import aiplatform
from ..utils.config import settings
from ..utils.logger import logger

class VertexAIEmbeddingsClient:
    """Client for Google Vertex AI embeddings."""
    
    def __init__(self):
        """Initialize embeddings client."""
        self._initialize_vertexai()
        self._setup_embeddings()
    
    def _initialize_vertexai(self):
        """Initialize Vertex AI platform."""
        try:
            aiplatform.init(
                project=settings.project_id,
                location=settings.location
            )
            logger.info(f"Initialized Vertex AI embeddings for project: {settings.project_id}")
        except Exception as e:
            logger.error(f"Failed to initialize Vertex AI for embeddings: {e}")
            raise
    
    def _setup_embeddings(self):
        """Setup the embeddings model."""
        try:
            self.embeddings = VertexAIEmbeddings(
                model_name=settings.embedding_model,
                project=settings.project_id,
                location=settings.location
            )
            logger.info(f"Initialized embeddings model: {settings.embedding_model}")
        except Exception as e:
            logger.error(f"Failed to setup embeddings: {e}")
            raise
    
    def embed_documents(self, texts: List[str]) -> List[List[float]]:
        """Embed a list of documents."""
        try:
            embeddings = self.embeddings.embed_documents(texts)
            logger.debug(f"Embedded {len(texts)} documents")
            return embeddings
        except Exception as e:
            logger.error(f"Error embedding documents: {e}")
            raise
    
    def embed_query(self, text: str) -> List[float]:
        """Embed a single query."""
        try:
            embedding = self.embeddings.embed_query(text)
            logger.debug("Embedded query")
            return embedding
        except Exception as e:
            logger.error(f"Error embedding query: {e}")
            raise

# Global instance
embeddings_client = None

def get_embeddings_client() -> VertexAIEmbeddingsClient:
    """Get or create VertexAI embeddings client instance."""
    global embeddings_client
    if embeddings_client is None:
        embeddings_client = VertexAIEmbeddingsClient()
    return embeddings_client
