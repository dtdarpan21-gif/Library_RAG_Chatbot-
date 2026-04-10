#!/bin/bash

# RAG Chatbot Resume Script  
# Resumes all paused services

echo "▶️  Resuming RAG Chatbot Services"
echo "================================"

GREEN='\033[0;32m'
YELLOW='\033[1;33m'
NC='\033[0m'

log_info() { echo -e "${GREEN}✅ $1${NC}"; }
log_warning() { echo -e "${YELLOW}⚠️  $1${NC}"; }

PROJECT_ID="rag-chatbot-project-470613"
REGION="us-central1"
SERVICE_NAME="rag-chatbot"

# Set project
gcloud config set project $PROJECT_ID

echo "🔄 Resuming services..."
echo ""

# 1. Scale Cloud Run back to normal
echo "1️⃣ Scaling Cloud Run service back to normal..."
if gcloud run services update $SERVICE_NAME \
    --region=$REGION \
    --min-instances=0 \
    --max-instances=10 \
    --quiet 2>/dev/null; then
    log_info "Cloud Run scaled back to normal capacity"
    
    # Get service URL
    SERVICE_URL=$(gcloud run services describe $SERVICE_NAME --region $REGION --format 'value(status.url)' 2>/dev/null)
    if [ ! -z "$SERVICE_URL" ]; then
        log_info "Cloud service available at: $SERVICE_URL"
    fi
else
    log_warning "Cloud Run service not found - may need redeployment"
fi

# 2. Option to start local development server
echo "2️⃣ Local development server options..."
echo ""
read -p "Do you want to start local development server? (y/n): " -r
if [[ $REPLY =~ ^[Yy]$ ]]; then
    echo "🔄 Starting local development server..."
    echo "Visit: http://localhost:8080"
    echo "Press Ctrl+C to stop when done"
    echo ""
    # Check if environment is set up
    if [ -f ".env" ] && [ -f "service-account-key.json" ]; then
        export GOOGLE_APPLICATION_CREDENTIALS="$(pwd)/service-account-key.json"
        export PROJECT_ID="$PROJECT_ID"
        python -m uvicorn src.api.main:app --reload --port 8080
    else
        log_warning "Environment not properly configured. Run ./scripts/setup_gcp.sh first"
    fi
else
    log_info "Local server not started (Cloud Run service is still available)"
fi

# 3. Update state
echo "3️⃣ Updating service state..."
echo "$(date): Services resumed" > .service_state
log_info "Service state updated"

echo ""
echo "🎉 Services Resumed Successfully!"
echo ""
if [ ! -z "$SERVICE_URL" ]; then
    echo "🔗 Your RAG Chatbot is available at:"
    echo "   $SERVICE_URL"
    echo ""
fi
