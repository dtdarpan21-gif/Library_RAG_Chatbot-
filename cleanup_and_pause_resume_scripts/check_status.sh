#!/bin/bash

# RAG Chatbot Status Checker
echo "📊 RAG Chatbot Service Status"
echo "============================="

GREEN='\033[0;32m'
RED='\033[0;31m'
YELLOW='\033[1;33m'
NC='\033[0m'

PROJECT_ID="rag-chatbot-project-470613"
REGION="us-central1"
SERVICE_NAME="rag-chatbot"

# Check local server
echo "🖥️  Local Development Server:"
if pgrep -f "uvicorn.*src.api.main:app" > /dev/null; then
    echo -e "   Status: ${GREEN}RUNNING${NC} (http://localhost:8080)"
else
    echo -e "   Status: ${YELLOW}STOPPED${NC}"
fi

echo ""

# Check Cloud Run service
echo "☁️  Cloud Run Service:"
gcloud config set project $PROJECT_ID --quiet
if SERVICE_URL=$(gcloud run services describe $SERVICE_NAME --region $REGION --format 'value(status.url)' 2>/dev/null); then
    echo -e "   Status: ${GREEN}DEPLOYED${NC}"
    echo "   URL: $SERVICE_URL"
    
    # Check if service is accessible
    if curl -s --max-time 10 "$SERVICE_URL" > /dev/null 2>&1; then
        echo -e "   Health: ${GREEN}HEALTHY${NC}"
    else
        echo -e "   Health: ${YELLOW}SLEEPING (will wake on request)${NC}"
    fi
else
    echo -e "   Status: ${RED}NOT DEPLOYED${NC}"
fi

echo ""

# Check service state file
echo "🔍 Last Action:"
if [ -f ".service_state" ]; then
    cat .service_state
else
    echo "   No previous state recorded"
fi

echo ""
echo "💡 Available commands:"
echo "   ./pause_services.sh   - Pause all services"
echo "   ./resume_services.sh  - Resume all services"
echo "   ./check_status.sh     - Check current status"
