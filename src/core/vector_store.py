"""Vector store implementation using ChromaDB."""

from typing import List, Dict, Any, Optional, Tuple
import chromadb
from chromadb.config import Settings as ChromaSettings
from langchain_community.vectorstores import Chroma
from langchain_core.documents import Document
from .embeddings import get_embeddings_client
from ..utils.config import settings
from ..utils.logger import logger

class VectorStore:
    """ChromaDB-based vector store for document retrieval."""
    
    def __init__(self):
        """Initialize vector store."""
        self.embeddings_client = get_embeddings_client()
        self._setup_chroma()
    
    def _setup_chroma(self):
        """Setup ChromaDB client and collection."""
        try:
            # Create ChromaDB client
            self.chroma_client = chromadb.PersistentClient(
                path=settings.chroma_persist_directory,
                settings=ChromaSettings(anonymized_telemetry=False)
            )
            
            # Initialize Langchain ChromaDB
            self.vector_store = Chroma(
                client=self.chroma_client,
                collection_name="rag_documents",
                embedding_function=self.embeddings_client.embeddings,
                persist_directory=settings.chroma_persist_directory
            )
            
            logger.info(f"Initialized ChromaDB at: {settings.chroma_persist_directory}")
            
        except Exception as e:
            logger.error(f"Failed to setup ChromaDB: {e}")
            raise
    
    def add_documents(
        self,
        documents: List[Document],
        metadatas: Optional[List[Dict[str, Any]]] = None
    ) -> List[str]:
        """Add documents to the vector store."""
        try:
            # Add metadata to documents if provided
            if metadatas:
                for doc, metadata in zip(documents, metadatas):
                    doc.metadata.update(metadata)
            
            # Add to vector store
            ids = self.vector_store.add_documents(documents)
            
            logger.info(f"Added {len(documents)} documents to vector store")
            return ids
            
        except Exception as e:
            logger.error(f"Error adding documents to vector store: {e}")
            raise
    
    def similarity_search(
        self,
        query: str,
        k: int = None,
        filter: Optional[Dict[str, Any]] = None
    ) -> List[Document]:
        """Search for similar documents."""
        try:
            k = k or settings.similarity_top_k
            
            if filter:
                results = self.vector_store.similarity_search(
                    query=query,
                    k=k,
                    filter=filter
                )
            else:
                results = self.vector_store.similarity_search(
                    query=query,
                    k=k
                )
            
            logger.debug(f"Found {len(results)} similar documents")
            return results
            
        except Exception as e:
            logger.error(f"Error in similarity search: {e}")
            return []
    
    def similarity_search_with_score(
        self,
        query: str,
        k: int = None,
        filter: Optional[Dict[str, Any]] = None
    ) -> List[Tuple[Document, float]]:
        """Search for similar documents with similarity scores."""
        try:
            k = k or settings.similarity_top_k
            
            if filter:
                results = self.vector_store.similarity_search_with_score(
                    query=query,
                    k=k,
                    filter=filter
                )
            else:
                results = self.vector_store.similarity_search_with_score(
                    query=query,
                    k=k
                )
            
            logger.debug(f"Found {len(results)} similar documents with scores")
            return results
            
        except Exception as e:
            logger.error(f"Error in similarity search with score: {e}")
            return []
    
    def delete_documents(self, ids: List[str]) -> bool:
        """Delete documents by IDs."""
        try:
            self.vector_store.delete(ids=ids)
            logger.info(f"Deleted {len(ids)} documents from vector store")
            return True
            
        except Exception as e:
            logger.error(f"Error deleting documents: {e}")
            return False
    
    def delete_by_metadata(self, metadata_filter: Dict[str, Any]) -> bool:
        """Delete documents by metadata filter."""
        try:
            # First, find documents matching the filter
            collection = self.chroma_client.get_collection("rag_documents")
            results = collection.get(where=metadata_filter)
            
            if results['ids']:
                collection.delete(ids=results['ids'])
                logger.info(f"Deleted {len(results['ids'])} documents by metadata filter")
                return True
            else:
                logger.info("No documents found matching the metadata filter")
                return True
                
        except Exception as e:
            logger.error(f"Error deleting documents by metadata: {e}")
            return False
    
    def get_collection_info(self) -> Dict[str, Any]:
        """Get information about the current collection."""
        try:
            collection = self.chroma_client.get_collection("rag_documents")
            count = collection.count()
            
            return {
                "collection_name": "rag_documents",
                "document_count": count,
                "persist_directory": settings.chroma_persist_directory
            }
            
        except Exception as e:
            logger.error(f"Error getting collection info: {e}")
            return {}

# Global instance
vector_store_instance = None

def get_vector_store() -> VectorStore:
    """Get or create vector store instance."""
    global vector_store_instance
    if vector_store_instance is None:
        vector_store_instance = VectorStore()
    return vector_store_instance
