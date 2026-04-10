"""Tests for FastAPI endpoints."""

import pytest
from fastapi.testclient import TestClient
from src.api.main import app

@pytest.fixture
def client():
    """Create test client for FastAPI app."""
    return TestClient(app)

def test_health_endpoint(client):
    """Test health check endpoint."""
    response = client.get("/api/v1/health")
    assert response.status_code == 200
    
    data = response.json()
    assert 'status' in data
    assert 'timestamp' in data
    assert 'version' in data
    assert 'components' in data

def test_status_endpoint(client):
    """Test system status endpoint."""
    response = client.get("/api/v1/status")
    assert response.status_code == 200
    
    data = response.json()
    assert 'status' in data
    assert 'vector_store' in data
    assert 'memory' in data

def test_query_endpoint(client):
    """Test query endpoint."""
    query_data = {
        "question": "What is the meaning of life?",
        "include_sources": True,
        "max_sources": 3
    }
    
    response = client.post("/api/v1/query", json=query_data)
    assert response.status_code == 200
    
    data = response.json()
    assert 'response' in data
    assert 'thread_id' in data
    assert 'confidence' in data
    assert 'hallucination_check' in data

def test_query_endpoint_validation(client):
    """Test query endpoint validation."""
    # Empty query
    response = client.post("/api/v1/query", json={})
    assert response.status_code == 422
    
    # Invalid max_sources
    query_data = {
        "question": "Test question",
        "max_sources": 0
    }
    response = client.post("/api/v1/query", json=query_data)
    assert response.status_code == 422

def test_conversation_endpoints(client):
    """Test conversation management endpoints."""
    # Get non-existent conversation
    response = client.get("/api/v1/conversation/nonexistent")
    assert response.status_code == 200
    
    data = response.json()
    assert data['total_messages'] == 0
    
    # Clear non-existent conversation
    response = client.delete("/api/v1/conversation/nonexistent")
    assert response.status_code == 200
