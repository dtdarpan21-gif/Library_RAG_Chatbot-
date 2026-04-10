#!/bin/bash

# Clean up only local files and processes
echo "🧹 Cleaning up local environment only..."

# Stop local processes
pkill -f "uvicorn.*src.api.main:app" 2>/dev/null || echo "No local processes running"

# Clean local files
rm -f service-account-key.json .env *.log
rm -rf data/vectordb/* data/uploads/* logs/*

# Clean temporary files
find . -name "*.pyc" -delete
find . -name "__pycache__" -type d -exec rm -rf {} + 2>/dev/null || true

echo "✅ Local cleanup completed!"
