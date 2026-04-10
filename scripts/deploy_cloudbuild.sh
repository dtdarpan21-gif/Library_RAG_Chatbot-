#!/bin/bash
set -e

echo "🚀 Deploying RAG Chatbot using Cloud Build (No Docker Required)"
echo "================================================================"

PROJECT_ID="vishal-hw-rag-chatbot"
REGION="us-central1"
SERVICE_NAME="rag-chatbot"
IMAGE_NAME="$REGION-docker.pkg.dev/$PROJECT_ID/rag-chatbot/$SERVICE_NAME"

# Set gcloud project
gcloud config set project $PROJECT_ID

# Enable Cloud Build API (if not already enabled)
echo "🔌 Ensuring Cloud Build API is enabled..."
gcloud services enable cloudbuild.googleapis.com

# Build using Cloud Build (no local Docker needed!)
echo "🐳 Building image using Cloud Build..."
echo "This will build your Docker image in Google Cloud (not locally)"
gcloud builds submit --tag $IMAGE_NAME

# Deploy to Cloud Run
echo "🚀 Deploying to Cloud Run..."
gcloud run deploy $SERVICE_NAME \
    --image $IMAGE_NAME \
    --platform managed \
    --region $REGION \
    --allow-unauthenticated \
    --service-account "rag-chatbot-sa@$PROJECT_ID.iam.gserviceaccount.com" \
    --memory 4Gi \
    --cpu 2 \
    --timeout 3600 \
    --concurrency 1000 \
    --max-instances 10 \
    --set-env-vars "PROJECT_ID=$PROJECT_ID,LOCATION=$REGION" \
    --port 8080

# Get the service URL
SERVICE_URL=$(gcloud run services describe $SERVICE_NAME --region $REGION --format 'value(status.url)')

echo ""
echo "🎉 DEPLOYMENT COMPLETED SUCCESSFULLY!"
echo "=================================================="
echo ""
echo "🔗 Your RAG Chatbot is live at:"
echo "   $SERVICE_URL"
echo ""
echo "✅ Features Available:"
echo "  • Upload PDF, DOCX, TXT, MD files"
echo "  • Ask questions about document content"
echo "  • Get AI responses with source citations"
echo "  • Conversation memory and context following"
echo "  • Automatic scaling and global accessibility"
echo ""
echo "📊 Management Commands:"
echo "  • View logs: gcloud logs read --follow --filter='resource.type=\"cloud_run_revision\"'"
echo "  • Update service: gcloud run services update $SERVICE_NAME --region $REGION"
echo "  • Delete service: gcloud run services delete $SERVICE_NAME --region $REGION"
echo ""
echo "💡 Tips:"
echo "  • The URL is publicly accessible (no VPN needed)"
echo "  • Try uploading your ML_AI document again"
echo "  • Authentication will work perfectly in cloud environment"
