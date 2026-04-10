#!/bin/bash

# RAG Chatbot Deployment Script for Google Cloud Run
# This script builds and deploys the RAG chatbot to Cloud Run

set -e

echo "🚀 Deploying RAG Chatbot to Google Cloud Run"
echo "============================================"

# Load environment variables
if [ -f .env ]; then
    source .env
fi

# Check required variables
if [ -z "$PROJECT_ID" ]; then
    echo "📋 Please enter your GCP Project ID:"
    read -r PROJECT_ID
fi

if [ -z "$REGION" ]; then
    REGION="us-central1"
fi

SERVICE_NAME="rag-chatbot"
IMAGE_NAME="$REGION-docker.pkg.dev/$PROJECT_ID/rag-chatbot/$SERVICE_NAME"

echo "🔧 Configuration:"
echo "  Project ID: $PROJECT_ID"
echo "  Region: $REGION"
echo "  Service Name: $SERVICE_NAME"
echo "  Image: $IMAGE_NAME"

# Configure Docker to use gcloud as a credential helper
echo "🔐 Configuring Docker authentication..."
gcloud auth configure-docker $REGION-docker.pkg.dev

# Build the Docker image
echo "🐳 Building Docker image..."
docker build -t $IMAGE_NAME .

# Push the image to Artifact Registry
echo "📤 Pushing image to Artifact Registry..."
docker push $IMAGE_NAME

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
    --set-env-vars "PROJECT_ID=$PROJECT_ID,LOCATION=$REGION,GOOGLE_APPLICATION_CREDENTIALS=/app/service-account-key.json" \
    --port 8080

# Get the service URL
SERVICE_URL=$(gcloud run services describe $SERVICE_NAME --region $REGION --format 'value(status.url)')

echo ""
echo "🎉 Deployment completed successfully!"
echo ""
echo "🔗 Your RAG Chatbot is available at:"
echo "   $SERVICE_URL"
echo ""
echo "📊 Monitoring and logs:"
echo "   Logs: gcloud logs read --follow --format=json --project=$PROJECT_ID --filter='resource.type="cloud_run_revision" resource.labels.service_name="$SERVICE_NAME"'"
echo "   Metrics: https://console.cloud.google.com/run/detail/$REGION/$SERVICE_NAME"
echo ""
echo "🔧 Management commands:"
echo "   Update service: gcloud run services update $SERVICE_NAME --region $REGION"
echo "   Delete service: gcloud run services delete $SERVICE_NAME --region $REGION"
echo "   View service: gcloud run services describe $SERVICE_NAME --region $REGION"
