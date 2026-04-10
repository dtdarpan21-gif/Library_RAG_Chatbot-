#!/bin/bash

# RAG Chatbot Complete Cleanup Script
# This script removes ALL resources created during deployment

set -e

echo "🧹 RAG Chatbot Complete Cleanup"
echo "==============================="
echo "⚠️  WARNING: This will delete ALL resources for the RAG Chatbot project!"
echo ""

# Colors for output
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
NC='\033[0m'

log_info() { echo -e "${GREEN}✅ $1${NC}"; }
log_warning() { echo -e "${YELLOW}⚠️  $1${NC}"; }
log_error() { echo -e "${RED}❌ $1${NC}"; }

# Configuration
PROJECT_ID="vishal-hw-rag-chatbot"
REGION="us-central1"
SERVICE_NAME="rag-chatbot"
SERVICE_ACCOUNT_NAME="rag-chatbot-sa"
REPOSITORY_NAME="rag-chatbot"
BUCKET_NAME="$PROJECT_ID-rag-uploads"

# Confirmation prompt
echo "Resources to be deleted:"
echo "  • Cloud Run service: $SERVICE_NAME"
echo "  • Docker images in Artifact Registry"
echo "  • Artifact Registry repository: $REPOSITORY_NAME"
echo "  • Service account: $SERVICE_ACCOUNT_NAME"
echo "  • Storage bucket: $BUCKET_NAME"
echo "  • IAM policy bindings"
echo "  • Local files: service-account-key.json, .env"
echo ""
read -p "Are you sure you want to delete ALL these resources? (y/N): " -r
if [[ ! $REPLY =~ ^[Yy]$ ]]; then
    echo "Cleanup cancelled."
    exit 0
fi

echo ""
echo "🗑️  Starting cleanup process..."

# Set project
gcloud config set project $PROJECT_ID

# 1. Delete Cloud Run service
echo "🔄 Deleting Cloud Run service..."
if gcloud run services delete $SERVICE_NAME --region=$REGION --quiet 2>/dev/null; then
    log_info "Cloud Run service deleted"
else
    log_warning "Cloud Run service not found or already deleted"
fi

# 2. Delete Docker images from Artifact Registry
echo "🔄 Deleting Docker images..."
if gcloud artifacts docker images list $REGION-docker.pkg.dev/$PROJECT_ID/$REPOSITORY_NAME --quiet --format="value(IMAGE)" | head -10 | while read image; do
    if [ ! -z "$image" ]; then
        gcloud artifacts docker images delete "$image" --quiet 2>/dev/null || true
    fi
done; then
    log_info "Docker images deleted"
fi

# 3. Delete Artifact Registry repository
echo "🔄 Deleting Artifact Registry repository..."
if gcloud artifacts repositories delete $REPOSITORY_NAME --location=$REGION --quiet 2>/dev/null; then
    log_info "Artifact Registry repository deleted"
else
    log_warning "Artifact Registry repository not found or already deleted"
fi

# 4. Delete service account keys
echo "🔄 Deleting service account keys..."
SERVICE_ACCOUNT_EMAIL="$SERVICE_ACCOUNT_NAME@$PROJECT_ID.iam.gserviceaccount.com"
if gcloud iam service-accounts keys list --iam-account=$SERVICE_ACCOUNT_EMAIL --format="value(KEY_ID)" 2>/dev/null | while read key_id; do
    if [ ! -z "$key_id" ] && [ "$key_id" != "KEY_ID" ]; then
        gcloud iam service-accounts keys delete "$key_id" --iam-account=$SERVICE_ACCOUNT_EMAIL --quiet 2>/dev/null || true
    fi
done; then
    log_info "Service account keys deleted"
fi

# 5. Remove IAM policy bindings
echo "🔄 Removing IAM policy bindings..."
ROLES=("roles/aiplatform.user" "roles/storage.objectAdmin" "roles/logging.logWriter")
for role in "${ROLES[@]}"; do
    if gcloud projects remove-iam-policy-binding $PROJECT_ID \
        --member="serviceAccount:$SERVICE_ACCOUNT_EMAIL" \
        --role="$role" --quiet 2>/dev/null; then
        log_info "Removed IAM binding: $role"
    else
        log_warning "IAM binding not found: $role"
    fi
done

# 6. Delete service account
echo "🔄 Deleting service account..."
if gcloud iam service-accounts delete $SERVICE_ACCOUNT_EMAIL --quiet 2>/dev/null; then
    log_info "Service account deleted"
else
    log_warning "Service account not found or already deleted"
fi

# 7. Delete storage bucket
echo "🔄 Deleting storage bucket..."
if gsutil rm -r gs://$BUCKET_NAME/ 2>/dev/null; then
    log_info "Storage bucket deleted"
else
    log_warning "Storage bucket not found or already deleted"
fi

# 8. Clean up local files
echo "🔄 Cleaning up local files..."
LOCAL_FILES=("service-account-key.json" ".env" "deploy_now.sh" "deploy_cloudbuild.sh" "quick_deploy.sh")
for file in "${LOCAL_FILES[@]}"; do
    if [ -f "$file" ]; then
        rm -f "$file"
        log_info "Deleted local file: $file"
    fi
done

# 9. Clean up local data directories
echo "🔄 Cleaning up local data..."
if [ -d "data/vectordb" ]; then
    rm -rf data/vectordb/*
    log_info "Cleared vector database"
fi

if [ -d "data/uploads" ]; then
    rm -rf data/uploads/*
    log_info "Cleared uploads directory"
fi

if [ -d "logs" ]; then
    rm -rf logs/*
    log_info "Cleared logs directory"
fi

# 10. Stop any running local processes
echo "🔄 Stopping local processes..."
if pkill -f "uvicorn.*src.api.main:app" 2>/dev/null; then
    log_info "Stopped local uvicorn processes"
else
    log_warning "No local uvicorn processes found"
fi

echo ""
echo "🎉 Cleanup completed successfully!"
echo ""
echo "📋 Summary of deleted resources:"
echo "  • Cloud Run service and all revisions"
echo "  • Docker container images"
echo "  • Artifact Registry repository"
echo "  • Service account and all keys"
echo "  • IAM policy bindings"
echo "  • Storage bucket and contents"
echo "  • Local configuration files"
echo "  • Local data and logs"
echo ""
echo "💡 Note: The following are NOT deleted (manual cleanup required if needed):"
echo "  • GCP Project: $PROJECT_ID"
echo "  • Enabled APIs (Cloud Run, Artifact Registry, Vertex AI)"
echo "  • Project-level IAM permissions"
echo ""
log_info "All RAG Chatbot resources have been cleaned up!"
