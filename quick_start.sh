#!/bin/bash

# Quick Start Script for RAG Chatbot
# This script provides a guided setup experience

set -e

echo "🤖 RAG Chatbot - Quick Start Setup"
echo "================================="
echo ""

# Check if running in correct directory
if [ ! -f "requirements.txt" ]; then
    echo "❌ Error: Please run this script from the rag-chatbot-gcp directory"
    exit 1
fi

echo "📋 Pre-flight checks:"

# Check gcloud
if command -v gcloud &> /dev/null; then
    echo "✅ gcloud CLI is installed"
else
    echo "❌ gcloud CLI is not installed"
    echo "   Please install: https://cloud.google.com/sdk/docs/install"
    exit 1
fi

# Check Docker
if command -v docker &> /dev/null; then
    echo "✅ Docker is installed"
else
    echo "⚠️  Docker is not installed (optional for local development)"
fi

# Check Python
if command -v python3 &> /dev/null; then
    PYTHON_VERSION=$(python3 --version | cut -d' ' -f2)
    echo "✅ Python $PYTHON_VERSION is installed"
else
    echo "❌ Python 3 is not installed"
    exit 1
fi

echo ""
echo "🚀 Starting setup process..."
echo ""

# Step 1: GCP Setup
echo "Step 1: Setting up Google Cloud Platform"
echo "========================================"
read -p "Do you want to run GCP setup? (y/n): " -n 1 -r
echo ""
if [[ $REPLY =~ ^[Yy]$ ]]; then
    ./scripts/setup_gcp.sh
    echo "✅ GCP setup completed"
else
    echo "⏭️  Skipping GCP setup (you'll need to configure manually)"
fi

echo ""

# Step 2: Python Environment
echo "Step 2: Setting up Python environment"
echo "====================================="
read -p "Do you want to install Python dependencies? (y/n): " -n 1 -r
echo ""
if [[ $REPLY =~ ^[Yy]$ ]]; then
    echo "📦 Installing Python dependencies..."
    pip install -r requirements.txt
    echo "✅ Dependencies installed"
else
    echo "⏭️  Skipping dependency installation"
fi

echo ""

# Step 3: Local Testing
echo "Step 3: Local testing"
echo "===================="
read -p "Do you want to test the application locally? (y/n): " -n 1 -r
echo ""
if [[ $REPLY =~ ^[Yy]$ ]]; then
    echo "🧪 Starting local server (Ctrl+C to stop)..."
    echo "🌐 Visit: http://localhost:8080"
    python -m uvicorn src.api.main:app --reload --port 8080
else
    echo "⏭️  Skipping local test"
fi

echo ""

# Step 4: Cloud Deployment
echo "Step 4: Cloud deployment"
echo "======================="
read -p "Do you want to deploy to Google Cloud Run? (y/n): " -n 1 -r
echo ""
if [[ $REPLY =~ ^[Yy]$ ]]; then
    ./scripts/deploy.sh
    echo "✅ Deployment completed"
else
    echo "⏭️  Skipping cloud deployment"
fi

echo ""
echo "🎉 Setup process completed!"
echo ""
echo "📚 What's next?"
echo "- Check README.md for detailed documentation"
echo "- Review DEPLOYMENT_GUIDE.md for advanced configuration"
echo "- Visit the Gradio interface to start using the chatbot"
echo "- Upload some PDF documents and ask questions!"
echo ""
echo "🔗 Useful links:"
echo "- Local app: http://localhost:8080"
echo "- API docs: http://localhost:8080/docs"
echo "- System status: http://localhost:8080/api/v1/status"
echo ""
echo "Happy chatting! 🤖💬"
