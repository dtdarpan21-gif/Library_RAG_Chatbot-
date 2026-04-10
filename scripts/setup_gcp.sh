#!/bin/bash

# RAG Chatbot GCP Setup Script
# This script sets up the necessary GCP services and configurations

set -e

echo "🚀 Setting up RAG Chatbot on Google Cloud Platform"
echo "=================================================="

# Check if gcloud is installed
if ! command -v gcloud &> /dev/null; then
    echo "❌ Error: gcloud CLI is not installed"
    echo "Please install gcloud CLI: https://cloud.google.com/sdk/docs/install"
    exit 1
fi

# Get project ID
if [ -z "$PROJECT_ID" ]; then
    echo "📋 Please enter your GCP Project ID:"
    read -r PROJECT_ID
fi

if [ -z "$PROJECT_ID" ]; then
    echo "❌ Error: PROJECT_ID is required"
    exit 1
fi

echo "🔧 Using Project ID: $PROJECT_ID"

# Set default project
gcloud config set project $PROJECT_ID

# Get region
if [ -z "$REGION" ]; then
    REGION="us-central1"
    echo "🌍 Using default region: $REGION"
fi

# Enable required APIs
echo "🔌 Enabling required APIs..."
gcloud services enable aiplatform.googleapis.com
gcloud services enable cloudbuild.googleapis.com
gcloud services enable run.googleapis.com
gcloud services enable storage.googleapis.com
gcloud services enable artifactregistry.googleapis.com

echo "✅ APIs enabled successfully"

# Create Artifact Registry repository for Docker images
echo "🐳 Creating Artifact Registry repository..."
gcloud artifacts repositories create rag-chatbot \
    --repository-format=docker \
    --location=$REGION \
    --description="RAG Chatbot container images" \
    || echo "Repository might already exist"

echo "✅ Artifact Registry repository ready"

# Create service account
echo "👤 Creating service account..."
gcloud iam service-accounts create rag-chatbot-sa \
    --display-name="RAG Chatbot Service Account" \
    --description="Service account for RAG Chatbot application" \
    || echo "Service account might already exist"

# Grant necessary permissions
echo "🔐 Granting permissions to service account..."
SERVICE_ACCOUNT_EMAIL="rag-chatbot-sa@$PROJECT_ID.iam.gserviceaccount.com"

gcloud projects add-iam-policy-binding $PROJECT_ID \
    --member="serviceAccount:$SERVICE_ACCOUNT_EMAIL" \
    --role="roles/aiplatform.user"

gcloud projects add-iam-policy-binding $PROJECT_ID \
    --member="serviceAccount:$SERVICE_ACCOUNT_EMAIL" \
    --role="roles/storage.objectAdmin"

gcloud projects add-iam-policy-binding $PROJECT_ID \
    --member="serviceAccount:$SERVICE_ACCOUNT_EMAIL" \
    --role="roles/logging.logWriter"

echo "✅ Permissions granted successfully"

# Create and download service account key
echo "🗝️  Creating service account key..."
gcloud iam service-accounts keys create service-account-key.json \
    --iam-account=$SERVICE_ACCOUNT_EMAIL

echo "✅ Service account key created: service-account-key.json"

# Create storage bucket for file uploads (optional)
BUCKET_NAME="$PROJECT_ID-rag-uploads"
echo "🪣 Creating storage bucket: $BUCKET_NAME"
gsutil mb -p $PROJECT_ID -c STANDARD -l $REGION gs://$BUCKET_NAME/ || echo "Bucket might already exist"

echo "✅ Storage bucket ready"

# Create .env file
echo "📝 Creating .env file..."
cat > .env << EOF
# Google Cloud Configuration
GOOGLE_APPLICATION_CREDENTIALS=service-account-key.json
PROJECT_ID=$PROJECT_ID
LOCATION=$REGION

# Vertex AI Configuration
MODEL_NAME=gemini-2.0-flash-001
EMBEDDING_MODEL=text-embedding-004

# Vector Database Configuration
VECTOR_DB_TYPE=chroma
CHROMA_PERSIST_DIRECTORY=./data/vectordb

# Application Configuration
APP_NAME=RAG Chatbot
VERSION=1.0.0
DEBUG=False
LOG_LEVEL=INFO

# Gradio Configuration
GRADIO_SERVER_NAME=0.0.0.0
GRADIO_SERVER_PORT=8080
GRADIO_SHARE=False

# Security
ALLOWED_FILE_TYPES=pdf,txt,docx,md
MAX_FILE_SIZE_MB=10
MAX_CONTEXT_LENGTH=8000
EOF

echo "✅ .env file created"

echo ""
echo "🎉 GCP setup completed successfully!"
echo ""
echo "📋 Next steps:"
echo "1. Review the created .env file and adjust settings if needed"
echo "2. Test the application locally: python -m uvicorn src.api.main:app --reload"
echo "3. Deploy to Cloud Run: ./scripts/deploy.sh"
echo ""
echo "📚 Important files created:"
echo "- service-account-key.json (keep this secure!)"
echo "- .env (configure your application)"
echo ""
echo "🔗 Useful commands:"
echo "- Check APIs: gcloud services list --enabled"
echo "- View service account: gcloud iam service-accounts describe $SERVICE_ACCOUNT_EMAIL"
echo "- List buckets: gsutil ls -p $PROJECT_ID"
