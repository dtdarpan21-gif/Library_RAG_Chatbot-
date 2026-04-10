"""Tests for RAG agent functionality."""

import pytest
import tempfile
import os
from src.agents.rag_agent import get_rag_agent
from src.utils.config import settings

@pytest.fixture
def rag_agent():
    """Get RAG agent instance for testing."""
    return get_rag_agent()

@pytest.fixture
def sample_text_file():
    """Create a sample text file for testing."""
    content = """
    This is a test document for the RAG system.
    It contains multiple paragraphs with different information.
    
    The RAG system should be able to process this document
    and answer questions about its content.
    """
    
    with tempfile.NamedTemporaryFile(mode='w', suffix='.txt', delete=False) as f:
        f.write(content)
        f.flush()
        yield f.name
    
    # Cleanup
    os.unlink(f.name)

def test_document_processing(rag_agent, sample_text_file):
    """Test document processing functionality."""
    result = rag_agent.process_documents([sample_text_file])
    
    assert result is not None
    assert 'processed_files' in result
    assert 'total_chunks' in result
    assert len(result['processed_files']) > 0
    assert result['total_chunks'] > 0

def test_query_processing(rag_agent):
    """Test query processing functionality."""
    # This test assumes some documents have been processed
    query = "What is this document about?"
    
    result = rag_agent.query(query)
    
    assert result is not None
    assert 'response' in result
    assert 'thread_id' in result
    assert 'confidence' in result
    assert isinstance(result['response'], str)
    assert isinstance(result['confidence'], float)

def test_memory_management(rag_agent):
    """Test conversation memory functionality."""
    thread_id = "test_thread_123"
    
    # First query
    result1 = rag_agent.query("Hello", thread_id=thread_id)
    assert result1['thread_id'] == thread_id
    
    # Second query in same thread
    result2 = rag_agent.query("What did I just say?", thread_id=thread_id)
    assert result2['thread_id'] == thread_id
    
    # Check conversation history
    history = rag_agent.get_conversation_history(thread_id)
    assert len(history) >= 2

def test_system_status(rag_agent):
    """Test system status functionality."""
    status = rag_agent.get_system_status()
    
    assert status is not None
    assert 'status' in status
    assert 'vector_store' in status
    assert 'memory' in status
