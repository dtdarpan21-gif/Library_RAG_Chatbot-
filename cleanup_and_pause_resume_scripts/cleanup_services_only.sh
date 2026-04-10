#!/bin/bash

# Quick cleanup - removes only running services
PROJECT_ID="rag-chatbot-project-470613"
REGION="us-central1"
SERVICE_NAME="rag-chatbot"

echo "🔄 Quick cleanup - stopping services only..."

# Delete Cloud Run service
gcloud run services delete $SERVICE_NAME --region=$REGION --quiet

# Stop local processes
pkill -f "uvicorn.*src.api.main:app" 2>/dev/null || true

echo "✅ Services stopped!"
