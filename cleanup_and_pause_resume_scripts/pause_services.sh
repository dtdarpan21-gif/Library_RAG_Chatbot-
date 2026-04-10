#!/bin/bash

# RAG Chatbot Pause Script
# Stops services without deleting any resources

echo "⏸️  Pausing RAG Chatbot Services"
echo "==============================="

# Colors for output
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

echo "🔄 Pausing services (no resources will be deleted)..."
echo ""

# 1. Stop local development server
echo "1️⃣ Stopping local development server..."
if pkill -f "uvicorn.*src.api.main:app" 2>/dev/null; then
    log_info "Local uvicorn server stopped"
else
    log_warning "No local uvicorn server was running"
fi

# 2. Scale Cloud Run to zero minimum instances (force sleep)
echo "2️⃣ Scaling Cloud Run service to minimum instances..."
if gcloud run services update $SERVICE_NAME \
    --region=$REGION \
    --min-instances=0 \
    --max-instances=1 \
    --quiet 2>/dev/null; then
    log_info "Cloud Run scaled to zero minimum instances"
else
    log_warning "Cloud Run service not found or already at minimum scale"
fi

# 3. Save current state
echo "3️⃣ Saving current state..."
echo "$(date): Services paused" > .service_state
log_info "Service state saved"

echo ""
echo "🎉 Services Paused Successfully!"
echo ""
echo "📋 What was paused:"
echo "  • Local development server (uvicorn) - STOPPED"
echo "  • Cloud Run service - SCALED TO ZERO (will auto-start on request)"
echo "  • All data and configurations - PRESERVED"
echo ""
echo "💡 Notes:"
echo "  • Cloud Run automatically sleeps when not in use (saves costs)"
echo "  • Your service URL still works - it will auto-wake on first request"
echo "  • All data in vector database is preserved"
echo "  • Service account and permissions remain active"
echo ""
log_info "To resume services, run: ./resume_services.sh"
