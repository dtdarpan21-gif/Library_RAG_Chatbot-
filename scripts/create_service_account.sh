#!/bin/bash

# Service Account Creation Script
# Creates a service account with minimal required permissions

set -e

echo "👤 Creating RAG Chatbot Service Account"
echo "======================================"

# Get project ID
if [ -z "$PROJECT_ID" ]; then
    echo "📋 Please enter your GCP Project ID:"
    read -r PROJECT_ID
fi

SA_NAME="rag-chatbot-sa"
SA_DISPLAY_NAME="RAG Chatbot Service Account"
SA_EMAIL="$SA_NAME@$PROJECT_ID.iam.gserviceaccount.com"

echo "🔧 Creating service account: $SA_EMAIL"

# Create service account
gcloud iam service-accounts create $SA_NAME \
    --display-name="$SA_DISPLAY_NAME" \
    --description="Service account for RAG Chatbot with minimal required permissions" \
    --project=$PROJECT_ID \
    || echo "Service account might already exist"

echo "🔐 Granting minimal required permissions..."

# Grant Vertex AI user role (for LLM and embeddings)
gcloud projects add-iam-policy-binding $PROJECT_ID \
    --member="serviceAccount:$SA_EMAIL" \
    --role="roles/aiplatform.user"

# Grant Cloud Storage admin (for file uploads if using GCS)
gcloud projects add-iam-policy-binding $PROJECT_ID \
    --member="serviceAccount:$SA_EMAIL" \
    --role="roles/storage.admin"

# Grant logging writer (for application logs)
gcloud projects add-iam-policy-binding $PROJECT_ID \
    --member="serviceAccount:$SA_EMAIL" \
    --role="roles/logging.logWriter"

# Grant monitoring metric writer (for application metrics)
gcloud projects add-iam-policy-binding $PROJECT_ID \
    --member="serviceAccount:$SA_EMAIL" \
    --role="roles/monitoring.metricWriter"

echo "🗝️  Creating service account key..."
gcloud iam service-accounts keys create service-account-key.json \
    --iam-account=$SA_EMAIL \
    --project=$PROJECT_ID

echo ""
echo "✅ Service account setup completed!"
echo ""
echo "📋 Service Account Details:"
echo "   Email: $SA_EMAIL"
echo "   Key file: service-account-key.json"
echo ""
echo "🔐 Granted permissions:"
echo "   - Vertex AI User (AI Platform access)"
echo "   - Storage Admin (file upload/download)"
echo "   - Logging Log Writer (application logging)"
echo "   - Monitoring Metric Writer (application metrics)"
echo ""
echo "⚠️  Security reminder:"
echo "   - Keep service-account-key.json secure and never commit to version control"
echo "   - Consider using workload identity for enhanced security in production"
echo "   - Regularly rotate service account keys"
