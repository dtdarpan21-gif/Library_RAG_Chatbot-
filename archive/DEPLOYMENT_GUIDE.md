# 🚀 RAG Chatbot - Complete Deployment Guide

## 📁 Project Structure

```
rag-chatbot-gcp/
├── 📄 README.md                       # Comprehensive documentation
├── 📄 requirements.txt                # Python dependencies
├── 📄 Dockerfile                      # Container configuration
├── 📄 app.yaml                        # App Engine configuration
├── 🔧 .env.example                    # Environment template
├── 📄 .gitignore                      # Git ignore rules
├── 
├── 📂 src/                            # Source code
│   ├── 📂 agents/                     # AI Agent components
│   │   ├── rag_agent.py               # Main RAG agent
│   │   ├── memory_manager.py          # Conversation memory
│   │   └── hallucination_guard.py     # Hallucination prevention
│   ├── 📂 core/                       # Core components
│   │   ├── llm_client.py              # Vertex AI client
│   │   ├── embeddings.py              # Embedding service
│   │   ├── vector_store.py            # ChromaDB integration
│   │   └── document_processor.py      # Document processing
│   ├── 📂 api/                        # API layer
│   │   ├── main.py                    # FastAPI + Gradio app
│   │   ├── routes.py                  # API endpoints
│   │   └── models.py                  # Pydantic models
│   └── 📂 utils/                      # Utilities
│       ├── config.py                  # Configuration management
│       ├── logger.py                  # Logging setup
│       └── helpers.py                 # Helper functions
├── 
├── 📂 scripts/                        # Deployment scripts
│   ├── 🔧 setup_gcp.sh               # GCP setup automation
│   ├── 🚀 deploy.sh                  # Cloud Run deployment
│   └── 👤 create_service_account.sh   # Service account setup
├── 
├── 📂 data/                           # Data directories
│   ├── 📂 uploads/                    # Uploaded documents
│   └── 📂 vectordb/                   # ChromaDB storage
├── 
└── 📂 tests/                          # Test files
    ├── test_agent.py                  # Agent tests
    └── test_api.py                    # API tests
```

## 🎯 Step-by-Step Deployment

### Step 1: Prerequisites ✅

1. **Google Cloud Account** with billing enabled
2. **Install gcloud CLI**: https://cloud.google.com/sdk/docs/install
3. **Install Docker** (for containerized deployment)
4. **Python 3.11+** (for local development)

### Step 2: Clone and Setup 📥

```bash
# Clone the project (assuming you've created it)
git clone <your-repo-url>
cd rag-chatbot-gcp

# Make scripts executable (if needed)
chmod +x scripts/*.sh
```

### Step 3: Google Cloud Setup ☁️

```bash
# Run the automated setup script
./scripts/setup_gcp.sh
```

This will automatically:
- ✅ Enable required GCP APIs (Vertex AI, Cloud Run, etc.)
- ✅ Create Artifact Registry for Docker images
- ✅ Create service account with minimal permissions
- ✅ Generate service account key file
- ✅ Create storage bucket for uploads
- ✅ Generate `.env` configuration file

### Step 4: Local Testing 🧪

```bash
# Install dependencies
pip install -r requirements.txt

# Run locally
python -m uvicorn src.api.main:app --reload --port 8080

# Visit: http://localhost:8080
```

### Step 5: Deploy to Cloud Run 🚀

```bash
# Deploy with single command
./scripts/deploy.sh
```

This will:
- ✅ Build Docker image
- ✅ Push to Artifact Registry  
- ✅ Deploy to Cloud Run
- ✅ Provide public URL

### Step 6: Test Your Deployment 🎉

1. **Access the Gradio Interface** at the provided URL
2. **Upload a PDF document** in the Upload tab
3. **Ask questions** about the document in the Chat tab
4. **Check system status** in the System Info tab

## 🔧 Configuration Details

### Cost-Effective Model Selection

The default configuration uses the most cost-effective models:

```env
MODEL_NAME=gemini-2.0-flash-001          # $0.15 input / $0.60 output per 1M tokens
EMBEDDING_MODEL=text-embedding-004       # Optimized cost-performance ratio
```

### Security Configuration

- 🔒 **File validation**: Size and type restrictions
- 🔐 **Service account**: Minimal required permissions
- 🛡️ **Input sanitization**: Prevents injection attacks
- 🔍 **Hallucination detection**: Built-in response validation

## 📊 Monitoring and Management

### View Logs
```bash
gcloud logs read --follow --filter='resource.type="cloud_run_revision"'
```

### Update Deployment
```bash
# After making changes
./scripts/deploy.sh
```

### Scale Service
```bash
gcloud run services update rag-chatbot \
  --region us-central1 \
  --max-instances 20 \
  --memory 4Gi
```

## 🐛 Troubleshooting

### Common Issues

1. **Authentication Error**
   ```
   Solution: Check service account key path and permissions
   ```

2. **Memory Limit Exceeded**
   ```bash
   gcloud run services update rag-chatbot \
     --region us-central1 --memory 4Gi
   ```

3. **API Not Enabled**
   ```bash
   gcloud services enable aiplatform.googleapis.com
   ```

### Health Checks

- **Application**: `https://your-url/api/v1/health`
- **System Status**: `https://your-url/api/v1/status`
- **API Docs**: `https://your-url/docs`

## 💰 Cost Estimation

For moderate usage (1000 queries/month):

| Service | Cost |
|---------|------|
| Gemini 2.0 Flash | $5-15/month |
| Cloud Run | $2-10/month |
| Storage | <$1/month |
| **Total** | **$7-25/month** |

## 🎯 Key Features Implemented

- ✅ **Multi-format Document Support** (PDF, DOCX, TXT, MD)
- ✅ **Conversation Memory** with context following
- ✅ **Hallucination Prevention** with confidence scoring
- ✅ **Agent-based Architecture** for extensibility
- ✅ **Source Citations** for transparency
- ✅ **Web Interface** with Gradio
- ✅ **REST API** for integration
- ✅ **Production Deployment** on Cloud Run
- ✅ **Cost Optimization** with efficient models
- ✅ **Security Features** and validation
- ✅ **Monitoring** and health checks
- ✅ **Automatic Scaling** with Cloud Run

## 📚 Next Steps

1. **Customize**: Modify prompts, models, or UI as needed
2. **Scale**: Adjust Cloud Run settings for your workload
3. **Monitor**: Set up alerts and monitoring dashboards
4. **Extend**: Add new document types or features
5. **Secure**: Implement authentication for production use

---

**🎉 Your RAG chatbot is now ready for production use!**
