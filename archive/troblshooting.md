I have .env as below, analyse error and suggest the fix :

.env as below
# Google Cloud Configuration
GOOGLE_APPLICATION_CREDENTIALS=service-account-key.json
PROJECT_ID=rag-chatbot-project-470613
LOCATION=us-central1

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




Requirement already satisfied: pycparser in /home/vishal/miniconda3/envs/run2/lib/python3.13/site-packages (from cffi>=1.14->cryptography>=3.1->unstructured-client->unstructured==0.18.14->-r requirements.txt (line 19)) (2.22)
✅ Dependencies installed

Step 3: Local testing
====================
Do you want to test the application locally? (y/n): n
⏭️  Skipping local test

Step 4: Cloud deployment
=======================
Do you want to deploy to Google Cloud Run? (y/n): y
🚀 Deploying RAG Chatbot to Google Cloud Run
============================================
.env: line 15: Chatbot: command not found