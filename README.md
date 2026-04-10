# Virtual RAG Chatbot 

RAG Chatbot is live at:
   
https://rag-chatbot-tatibckzpa-uc.a.run.app

A RAG (Retrieval-Augmented Generation) chatbot built with Google Vertex AI, ChromaDB, LangChain, and Gradio. Features include conversation memory, hallucination prevention, and agent-based architecture.

## Features

- ** Multi-format Document Support**: PDF, DOCX, TXT, and Markdown files
- ** Conversation Memory**: Maintains context across conversations
- ** Hallucination Prevention**: Built-in validation and confidence scoring
- ** Agent-based Architecture**: Modular, extensible design
- ** Source Citations**: Transparent source references
- ** Web Interface**: User-friendly Gradio interface
- ** Security**: File validation, size limits, and safe processing
- ** Cloud-Native**: Designed for Google Cloud Platform
- ** Monitoring**: Comprehensive logging and health checks
- ** Production-Ready**: Docker containerization and Cloud Run deployment

##  Architecture

```
┌─────────────────┐    ┌──────────────────┐    ┌─────────────────┐
│   Gradio UI     │    │   FastAPI        │    │  RAG Agent      │
│   File Upload   │────│   REST API       │────│  Memory Manager │
│   Chat Interface│    │   Routes         │    │  Halluc. Guard  │
└─────────────────┘    └──────────────────┘    └─────────────────┘
                                │
                       ┌────────┴────────┐
                       │                 │
                ┌──────────────┐  ┌──────────────┐
                │ Vertex AI    │  │  ChromaDB    │
                │ - Gemini LLM │  │  Vector Store│
                │ - Embeddings │  │  Similarity  │
                └──────────────┘  └──────────────┘
```

##  Quick Start

### 1. Clone the Repository

```bash
git clone https://github.com/your-username/virtual-rag-chatbot.git
cd virtual-rag-chatbot
```

### 2. Set Up Google Cloud Platform

Run the automated setup script:

```bash
./scripts/setup_gcp.sh
```

This script will:
- Enable required GCP APIs
- Create Artifact Registry repository
- Set up service account with minimal permissions
- Create storage bucket
- Generate `.env` configuration file

### 3. Deploy to Cloud Run

```bash
./scripts/deploy_cloudbuild.sh
```

The application will be available at a public URL provided after deployment.

##  Prerequisites

- **Google Cloud Account** with billing enabled
- **gcloud CLI** installed and configured
- **Docker** installed (for containerized deployment)
- **Python 3.11+** (for local development)

### Project Structure

```
virtual-rag-chatbot/
├── src/
│   ├── agents/          # RAG agent, memory, hallucination guard
│   ├── api/             # FastAPI routes and Gradio interface  
│   ├── core/            # LLM client, vector store, document processor
│   └── utils/           # Configuration, logging, helpers
├── data/
│   ├── uploads/         # Uploaded documents
│   └── vectordb/        # ChromaDB persistence
├── scripts/             # Deployment and setup scripts
├── tests/               # Test files
└── requirements.txt     # Python dependencies
```

### Key Components

1. **RAG Agent** (`src/agents/rag_agent.py`)
   - Orchestrates document processing and querying
   - Manages conversation context and memory
   - Implements hallucination prevention

2. **Memory Manager** (`src/agents/memory_manager.py`)  
   - Maintains conversation history
   - Handles context window management
   - Supports personalization

3. **Hallucination Guard** (`src/agents/hallucination_guard.py`)
   - Validates responses against context
   - Calculates confidence scores
   - Provides safety mechanisms

4. **Document Processor** (`src/core/document_processor.py`)
   - Handles multiple file formats
   - Implements chunking strategies
   - Extracts metadata

