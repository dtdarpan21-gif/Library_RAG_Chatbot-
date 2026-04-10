"""Main RAG Agent implementation."""

import uuid
from typing import List, Dict, Any, Optional, Tuple
from langchain_core.documents import Document
from ..core.llm_client import get_llm_client
from ..core.vector_store import get_vector_store
from ..core.document_processor import get_document_processor
from .memory_manager import get_memory_manager
from .hallucination_guard import get_hallucination_guard
from ..utils.config import settings
from ..utils.logger import logger

class RAGAgent:
    """RAG Agent with memory, context following, and hallucination prevention."""
    
    def __init__(self):
        """Initialize RAG agent."""
        self.llm_client = get_llm_client()
        self.vector_store = get_vector_store()
        self.document_processor = get_document_processor()
        self.memory_manager = get_memory_manager()
        self.hallucination_guard = get_hallucination_guard()
        
        self.system_prompt = """You are a helpful AI assistant with access to a knowledge base. Your goal is to provide accurate, helpful, and contextually relevant responses based on the provided information.

Instructions:
1. ALWAYS use the provided context to answer questions
2. If the context doesn't contain sufficient information, clearly state this limitation
3. Be precise and cite specific information from the context when possible
4. Maintain conversation continuity by referencing previous exchanges when relevant
5. If asked about something outside the knowledge base, explain your limitations
6. Provide structured, well-organized responses
7. Use a helpful and professional tone

Context Guidelines:
- Only use information explicitly provided in the context
- Do not make assumptions or fill in gaps with general knowledge
- If the context is ambiguous, ask for clarification
- Always acknowledge the source of your information

Remember: Accuracy and honesty are more important than completeness."""

    def process_documents(
        self,
        file_paths: List[str],
        metadata: Optional[Dict[str, Any]] = None
    ) -> Dict[str, Any]:
        """Process and index documents."""
        try:
            results = {
                "processed_files": [],
                "failed_files": [],
                "total_chunks": 0,
                "errors": []
            }
            
            all_chunks = []
            
            for file_path in file_paths:
                try:
                    logger.info(f"Processing document: {file_path}")
                    
                    # Process document
                    chunks = self.document_processor.process_file(file_path)
                    
                    if chunks:
                        # Add custom metadata if provided
                        if metadata:
                            for chunk in chunks:
                                chunk.metadata.update(metadata)
                        
                        all_chunks.extend(chunks)
                        results["processed_files"].append({
                            "file_path": file_path,
                            "chunks": len(chunks)
                        })
                        
                        logger.info(f"Successfully processed {file_path}: {len(chunks)} chunks")
                    else:
                        results["failed_files"].append({
                            "file_path": file_path,
                            "error": "No content extracted"
                        })
                        logger.warning(f"No content extracted from {file_path}")
                        
                except Exception as e:
                    error_msg = f"Error processing {file_path}: {str(e)}"
                    results["failed_files"].append({
                        "file_path": file_path,
                        "error": error_msg
                    })
                    results["errors"].append(error_msg)
                    logger.error(error_msg)
            
            # Add chunks to vector store
            if all_chunks:
                try:
                    self.vector_store.add_documents(all_chunks)
                    results["total_chunks"] = len(all_chunks)
                    logger.info(f"Added {len(all_chunks)} chunks to vector store")
                except Exception as e:
                    error_msg = f"Error adding documents to vector store: {str(e)}"
                    results["errors"].append(error_msg)
                    logger.error(error_msg)
            
            return results
            
        except Exception as e:
            logger.error(f"Error in process_documents: {e}")
            return {
                "processed_files": [],
                "failed_files": file_paths,
                "total_chunks": 0,
                "errors": [str(e)]
            }
    
    def query(
        self,
        question: str,
        thread_id: Optional[str] = None,
        include_sources: bool = True,
        max_sources: int = 3
    ) -> Dict[str, Any]:
        """Query the RAG system with memory and hallucination prevention."""
        try:
            # Generate thread ID if not provided
            if not thread_id:
                thread_id = str(uuid.uuid4())
            
            logger.info(f"Processing query for thread {thread_id}: {question[:100]}...")
            
            # Get conversation history
            chat_history = self.memory_manager.get_chat_history(
                thread_id=thread_id,
                limit=10  # Last 10 messages for context
            )
            
            # Retrieve relevant documents
            retrieved_docs = self.vector_store.similarity_search_with_score(
                query=question,
                k=max_sources
            )
            
            if not retrieved_docs:
                response = "I don't have any relevant information in my knowledge base to answer your question. Please make sure documents have been uploaded and indexed."
                
                # Add to memory
                self.memory_manager.add_message(thread_id, "user", question)
                self.memory_manager.add_message(thread_id, "assistant", response)
                
                return {
                    "response": response,
                    "sources": [],
                    "confidence": 0.0,
                    "thread_id": thread_id,
                    "hallucination_check": {
                        "is_valid": True,
                        "confidence": 0.0,
                        "issues": ["No relevant documents found"]
                    }
                }
            
            # Prepare context from retrieved documents
            context_parts = []
            sources = []
            
            for doc, score in retrieved_docs:
                context_parts.append(doc.page_content)
                sources.append({
                    "content": doc.page_content[:200] + "...",
                    "metadata": doc.metadata,
                    "similarity_score": float(score),
                    "source": doc.metadata.get("source", "Unknown"),
                    "filename": doc.metadata.get("filename", "Unknown"),
                    "page": doc.metadata.get("page", "")
                })
            
            context = "\n\n---\n\n".join(context_parts)
            
            # Generate response using LLM
            response = self.llm_client.generate_with_context(
                query=question,
                context=context,
                chat_history=chat_history
            )
            
            # Validate response for hallucinations
            is_valid, confidence, issues = self.hallucination_guard.validate_response(
                response=response,
                context=context,
                query=question
            )
            
            # Apply safety measures if needed
            if not is_valid:
                response = self.hallucination_guard.generate_safe_response(
                    original_response=response,
                    issues=issues,
                    confidence=confidence
                )
                logger.warning(f"Hallucination detected in response for thread {thread_id}")
            
            # Add source citations if requested
            if include_sources and sources:
                response = self.hallucination_guard.create_response_with_sources(
                    response=response,
                    sources=sources
                )
            
            # Update memory
            self.memory_manager.add_message(thread_id, "user", question)
            self.memory_manager.add_message(
                thread_id,
                "assistant", 
                response,
                metadata={
                    "sources_count": len(sources),
                    "confidence": confidence,
                    "hallucination_issues": issues
                }
            )
            
            return {
                "response": response,
                "sources": sources if include_sources else [],
                "confidence": confidence,
                "thread_id": thread_id,
                "hallucination_check": {
                    "is_valid": is_valid,
                    "confidence": confidence,
                    "issues": issues
                }
            }
            
        except Exception as e:
            logger.error(f"Error in query processing: {e}")
            error_response = "I apologize, but I encountered an error while processing your question. Please try again."
            
            return {
                "response": error_response,
                "sources": [],
                "confidence": 0.0,
                "thread_id": thread_id or str(uuid.uuid4()),
                "error": str(e),
                "hallucination_check": {
                    "is_valid": False,
                    "confidence": 0.0,
                    "issues": [f"System error: {str(e)}"]
                }
            }
    
    def get_conversation_history(
        self,
        thread_id: str,
        format_for_display: bool = True
    ) -> List[Dict[str, Any]]:
        """Get conversation history for a thread."""
        try:
            messages = self.memory_manager.get_chat_history(thread_id)
            
            if format_for_display:
                formatted_messages = []
                for msg in messages:
                    formatted_msg = {
                        "role": msg["role"],
                        "content": msg["content"],
                        "timestamp": msg.get("timestamp", ""),
                    }
                    
                    # Add metadata for assistant messages
                    if msg["role"] == "assistant" and "metadata" in msg:
                        formatted_msg["metadata"] = msg["metadata"]
                    
                    formatted_messages.append(formatted_msg)
                
                return formatted_messages
            
            return messages
            
        except Exception as e:
            logger.error(f"Error getting conversation history: {e}")
            return []
    
    def clear_conversation(self, thread_id: str) -> bool:
        """Clear conversation history for a thread."""
        try:
            if thread_id in self.memory_manager.conversations:
                del self.memory_manager.conversations[thread_id]
                logger.info(f"Cleared conversation for thread {thread_id}")
                return True
            return False
        except Exception as e:
            logger.error(f"Error clearing conversation: {e}")
            return False
    
    def delete_documents(self, file_filter: Dict[str, Any]) -> Dict[str, Any]:
        """Delete documents from vector store based on metadata filter."""
        try:
            success = self.vector_store.delete_by_metadata(file_filter)
            
            if success:
                logger.info(f"Deleted documents matching filter: {file_filter}")
                return {
                    "success": True,
                    "message": "Documents deleted successfully"
                }
            else:
                return {
                    "success": False,
                    "message": "Failed to delete documents"
                }
                
        except Exception as e:
            logger.error(f"Error deleting documents: {e}")
            return {
                "success": False,
                "message": f"Error: {str(e)}"
            }
    
    def get_system_status(self) -> Dict[str, Any]:
        """Get system status and statistics."""
        try:
            # Vector store info
            vector_info = self.vector_store.get_collection_info()
            
            # Memory stats
            memory_stats = self.memory_manager.get_memory_stats()
            
            # Clean up old conversations
            cleaned_conversations = self.memory_manager.cleanup_old_conversations()
            
            return {
                "status": "active",
                "vector_store": vector_info,
                "memory": memory_stats,
                "cleaned_conversations": cleaned_conversations,
                "settings": {
                    "model_name": settings.model_name,
                    "embedding_model": settings.embedding_model,
                    "max_context_length": settings.max_context_length,
                    "chunk_size": settings.chunk_size
                }
            }
            
        except Exception as e:
            logger.error(f"Error getting system status: {e}")
            return {
                "status": "error",
                "error": str(e)
            }

# Global instance
rag_agent_instance = None

def get_rag_agent() -> RAGAgent:
    """Get or create RAG agent instance."""
    global rag_agent_instance
    if rag_agent_instance is None:
        rag_agent_instance = RAGAgent()
    return rag_agent_instance
