"""API routes for the RAG chatbot."""

import os
import tempfile
from typing import List
from fastapi import APIRouter, HTTPException, UploadFile, File, Depends
from fastapi.responses import JSONResponse
from ..agents.rag_agent import get_rag_agent
from ..utils.config import settings
from ..utils.logger import logger
from ..utils.helpers import validate_file_type, validate_file_size, sanitize_filename
from .models import (
    QueryRequest, QueryResponse, DocumentUploadResponse,
    ConversationHistoryResponse, SystemStatusResponse,
    DeleteDocumentsRequest, DeleteDocumentsResponse,
    HealthResponse, ErrorResponse
)

router = APIRouter()

def get_agent():
    """Dependency to get RAG agent instance."""
    return get_rag_agent()

@router.post("/query", response_model=QueryResponse)
async def query_documents(request: QueryRequest, agent=Depends(get_agent)):
    """Query the RAG system."""
    try:
        logger.info(f"Received query: {request.question[:100]}...")
        
        result = agent.query(
            question=request.question,
            thread_id=request.thread_id,
            include_sources=request.include_sources,
            max_sources=request.max_sources
        )
        
        return QueryResponse(**result)
        
    except Exception as e:
        logger.error(f"Error processing query: {e}")
        raise HTTPException(status_code=500, detail=str(e))

@router.post("/upload", response_model=DocumentUploadResponse)
async def upload_documents(
    files: List[UploadFile] = File(...),
    agent=Depends(get_agent)
):
    """Upload and process documents."""
    try:
        if not files:
            raise HTTPException(status_code=400, detail="No files provided")
        
        # Validate files
        for file in files:
            if not validate_file_type(file.filename):
                raise HTTPException(
                    status_code=400,
                    detail=f"Unsupported file type: {file.filename}"
                )
        
        # Process uploaded files
        temp_files = []
        file_paths = []
        
        try:
            for file in files:
                # Create temporary file
                suffix = os.path.splitext(file.filename)[1]
                temp_file = tempfile.NamedTemporaryFile(delete=False, suffix=suffix)
                
                # Write uploaded content
                content = await file.read()
                temp_file.write(content)
                temp_file.close()
                
                # Validate file size
                if not validate_file_size(temp_file.name):
                    os.unlink(temp_file.name)
                    raise HTTPException(
                        status_code=400,
                        detail=f"File too large: {file.filename}"
                    )
                
                temp_files.append(temp_file.name)
                file_paths.append(temp_file.name)
            
            # Process documents
            result = agent.process_documents(
                file_paths=file_paths,
                metadata={
                    "uploaded_via": "api",
                    "original_filenames": [file.filename for file in files]
                }
            )
            
            return DocumentUploadResponse(**result)
            
        finally:
            # Clean up temporary files
            for temp_file in temp_files:
                try:
                    if os.path.exists(temp_file):
                        os.unlink(temp_file)
                except Exception as e:
                    logger.warning(f"Failed to clean up temp file {temp_file}: {e}")
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error uploading documents: {e}")
        raise HTTPException(status_code=500, detail=str(e))

@router.get("/conversation/{thread_id}", response_model=ConversationHistoryResponse)
async def get_conversation_history(thread_id: str, agent=Depends(get_agent)):
    """Get conversation history for a thread."""
    try:
        messages = agent.get_conversation_history(thread_id, format_for_display=True)
        
        return ConversationHistoryResponse(
            thread_id=thread_id,
            messages=messages,
            total_messages=len(messages)
        )
        
    except Exception as e:
        logger.error(f"Error getting conversation history: {e}")
        raise HTTPException(status_code=500, detail=str(e))

@router.delete("/conversation/{thread_id}")
async def clear_conversation(thread_id: str, agent=Depends(get_agent)):
    """Clear conversation history for a thread."""
    try:
        success = agent.clear_conversation(thread_id)
        
        if success:
            return {"message": f"Conversation {thread_id} cleared successfully"}
        else:
            return {"message": f"Conversation {thread_id} not found"}
        
    except Exception as e:
        logger.error(f"Error clearing conversation: {e}")
        raise HTTPException(status_code=500, detail=str(e))

@router.delete("/documents", response_model=DeleteDocumentsResponse)
async def delete_documents(request: DeleteDocumentsRequest, agent=Depends(get_agent)):
    """Delete documents from the vector store."""
    try:
        # Build filter from request
        filter_dict = {}
        if request.filename:
            filter_dict["filename"] = request.filename
        if request.file_hash:
            filter_dict["file_hash"] = request.file_hash
        if request.source:
            filter_dict["source"] = request.source
        
        if not filter_dict:
            raise HTTPException(
                status_code=400,
                detail="At least one filter criteria must be provided"
            )
        
        result = agent.delete_documents(filter_dict)
        return DeleteDocumentsResponse(**result)
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error deleting documents: {e}")
        raise HTTPException(status_code=500, detail=str(e))

@router.get("/status", response_model=SystemStatusResponse)
async def get_system_status(agent=Depends(get_agent)):
    """Get system status and statistics."""
    try:
        status = agent.get_system_status()
        return SystemStatusResponse(**status)
        
    except Exception as e:
        logger.error(f"Error getting system status: {e}")
        raise HTTPException(status_code=500, detail=str(e))

@router.get("/health", response_model=HealthResponse)
async def health_check():
    """Health check endpoint."""
    try:
        components = {}
        
        # Check vector store
        try:
            from ..core.vector_store import get_vector_store
            vector_store = get_vector_store()
            vector_store.get_collection_info()
            components["vector_store"] = "healthy"
        except Exception:
            components["vector_store"] = "unhealthy"
        
        # Check LLM client
        try:
            from ..core.llm_client import get_llm_client
            llm_client = get_llm_client()
            components["llm_client"] = "healthy"
        except Exception:
            components["llm_client"] = "unhealthy"
        
        overall_status = "healthy" if all(
            status == "healthy" for status in components.values()
        ) else "degraded"
        
        return HealthResponse(
            status=overall_status,
            timestamp=datetime.now().isoformat(),
            version=settings.version,
            components=components
        )
        
    except Exception as e:
        logger.error(f"Health check failed: {e}")
        return HealthResponse(
            status="unhealthy",
            timestamp=datetime.now().isoformat(),
            version=settings.version,
            components={"system": "unhealthy"}
        )

from datetime import datetime
