"""Pydantic models for API requests and responses."""

from typing import List, Dict, Any, Optional
from pydantic import BaseModel, Field
from datetime import datetime

class QueryRequest(BaseModel):
    """Request model for querying the RAG system."""
    question: str = Field(..., min_length=1, max_length=2000, description="The question to ask")
    thread_id: Optional[str] = Field(None, description="Conversation thread ID")
    include_sources: bool = Field(True, description="Whether to include source citations")
    max_sources: int = Field(3, ge=1, le=10, description="Maximum number of sources to retrieve")

class QueryResponse(BaseModel):
    """Response model for RAG queries."""
    response: str = Field(..., description="The generated response")
    thread_id: str = Field(..., description="Conversation thread ID")
    sources: List[Dict[str, Any]] = Field(default=[], description="Source documents")
    confidence: float = Field(..., ge=0.0, le=1.0, description="Response confidence score")
    hallucination_check: Dict[str, Any] = Field(..., description="Hallucination detection results")
    error: Optional[str] = Field(None, description="Error message if any")

class DocumentUploadResponse(BaseModel):
    """Response model for document upload."""
    processed_files: List[Dict[str, Any]] = Field(..., description="Successfully processed files")
    failed_files: List[Dict[str, Any]] = Field(..., description="Failed files with errors")
    total_chunks: int = Field(..., description="Total number of chunks created")
    errors: List[str] = Field(default=[], description="Processing errors")

class ConversationMessage(BaseModel):
    """Model for conversation messages."""
    role: str = Field(..., description="Message role (user/assistant)")
    content: str = Field(..., description="Message content")
    timestamp: str = Field(..., description="Message timestamp")
    metadata: Optional[Dict[str, Any]] = Field(None, description="Additional metadata")

class ConversationHistoryResponse(BaseModel):
    """Response model for conversation history."""
    thread_id: str = Field(..., description="Conversation thread ID")
    messages: List[ConversationMessage] = Field(..., description="Conversation messages")
    total_messages: int = Field(..., description="Total number of messages")

class SystemStatusResponse(BaseModel):
    """Response model for system status."""
    status: str = Field(..., description="System status")
    vector_store: Dict[str, Any] = Field(..., description="Vector store information")
    memory: Dict[str, Any] = Field(..., description="Memory usage statistics")
    settings: Dict[str, Any] = Field(..., description="System settings")
    cleaned_conversations: Optional[int] = Field(None, description="Number of cleaned conversations")
    error: Optional[str] = Field(None, description="Error message if any")

class DeleteDocumentsRequest(BaseModel):
    """Request model for deleting documents."""
    filename: Optional[str] = Field(None, description="Filename to delete")
    file_hash: Optional[str] = Field(None, description="File hash to delete")
    source: Optional[str] = Field(None, description="Source path to delete")

class DeleteDocumentsResponse(BaseModel):
    """Response model for document deletion."""
    success: bool = Field(..., description="Whether deletion was successful")
    message: str = Field(..., description="Deletion result message")

class HealthResponse(BaseModel):
    """Response model for health check."""
    status: str = Field(..., description="Health status")
    timestamp: str = Field(..., description="Check timestamp")
    version: str = Field(..., description="Application version")
    components: Dict[str, str] = Field(..., description="Component health status")

# Error response models
class ErrorResponse(BaseModel):
    """Standard error response model."""
    error: str = Field(..., description="Error message")
    detail: Optional[str] = Field(None, description="Detailed error information")
    timestamp: str = Field(default_factory=lambda: datetime.now().isoformat(), description="Error timestamp")

class ValidationErrorResponse(BaseModel):
    """Validation error response model."""
    error: str = Field(..., description="Validation error message")
    details: List[Dict[str, Any]] = Field(..., description="Validation error details")
    timestamp: str = Field(default_factory=lambda: datetime.now().isoformat(), description="Error timestamp")
