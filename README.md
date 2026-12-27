# Agentic RAG – Internal Knowledge Assistant

An enterprise-style Agentic RAG application that allows users to upload internal documents and ask questions based on their content. It uses LangGraph to orchestrate an intelligent retrieval workflow with query rewriting, document relevance grading, and conditional routing to generate context-grounded responses.

## 🚀 Live Demo

- **Frontend:** https://rag-assistant-frontend-nine.vercel.app
- **Backend API:** https://rag-assistant-backend-9i0h.onrender.com
- **API Documentation:** https://rag-assistant-backend-9i0h.onrender.com/docs
- **GitHub Repository:** https://github.com/Parthsingh14/RAG-Assistant

> Note: The backend is hosted on Render's free tier and may take some time to wake up after inactivity.

---

![Architectural Diagram](assests/Architecture%20Diagram.png)

## 📌 Project Overview

The Internal Knowledge Assistant is designed to make information stored in documents easier to access through natural language conversations.

Instead of manually searching through multiple documents, users can upload files and ask questions. The system retrieves relevant document chunks, evaluates their relevance, and generates answers grounded in the available context.

The application combines traditional Retrieval-Augmented Generation (RAG) with an Agentic RAG workflow powered by LangGraph.

## ✨ Key Features

### 1. Document Ingestion
- Upload PDF, DOCX, and TXT documents.
- Extract text using document loaders.
- Split documents into smaller chunks using Recursive Character Text Splitting.
- Generate embeddings for document chunks.
- Store vectors and associated metadata in Pinecone.

### 2. Agentic RAG with LangGraph
- Query rewriting to improve retrieval for user questions.
- Document relevance grading to evaluate retrieved results.
- Conditional routing based on retrieval quality.
- Re-retrieval when the retrieved documents are not sufficiently relevant.
- Context-grounded answer generation.

### 3. Advanced Retrieval
- Semantic similarity search using Pinecone.
- Maximum Marginal Relevance (MMR) retrieval to improve result diversity.
- Metadata filtering to narrow down document retrieval.
- Configurable Top-K retrieval.

### 4. Conversational AI
- Conversational memory for contextual follow-up questions.
- Streaming responses for incremental answer delivery.
- Source attribution to identify supporting documents.
- Conversation and message persistence.

### 5. Document Management
- Upload and manage documents through the frontend.
- View uploaded documents.
- Delete documents and their associated Pinecone vectors.
- Store document metadata in PostgreSQL.

### 6. Full-Stack Application
- Interactive chat interface.
- Conversation history and new chat functionality.
- Document management interface.
- Markdown response rendering.
- Loading, error, and empty states.
- Responsive user interface.

### 7. Dockerization and Deployment
- Dockerized frontend and backend.
- PostgreSQL service through Docker Compose.
- Cloud-hosted frontend and backend.
- Hosted PostgreSQL database.

---

## 🏗️ System Architecture

```text
                    USER
                     |
                     ▼
             Next.js Frontend
                     |
                HTTP / Stream
                     |
                     ▼
              FastAPI Backend
                     |
          ┌──────────┴──────────┐
          |                     |
          ▼                     ▼
   Document Service       Chat Service
          |                     |
          ▼                     ▼
   Document Loader          LangGraph
          |                     |
          ▼              Query Rewriting
   Text Extraction              |
          |                     ▼
          ▼                 Retrieval
   Text Chunking                 |
          |                     ▼
          ▼                  Pinecone
   Gemini Embeddings             |
          |                     ▼
          ▼              Document Grading
       Pinecone                  |
                                ▼
                         Conditional Routing
                                |
                      ┌─────────┴─────────┐
                      |                   |
                  Relevant            Irrelevant
                      |                   |
                      ▼                   ▼
                  Generate          Rewrite Query
                   Answer                |
                      |                  ▼
                      |              Retrieval
                      |                  |
                      └────────┬─────────┘
                               |
                               ▼
                         Final Answer
                               |
                               ▼
                         Next.js UI

                    PostgreSQL
               Application Data Storage
```

---

## 🔄 How the RAG Pipeline Works

### Document Ingestion Flow

```text
Document Upload
      |
      ▼
FastAPI Backend
      |
      ▼
Document Loading
      |
      ▼
Text Extraction
      |
      ▼
Recursive Text Chunking
      |
      ▼
Gemini Embeddings
      |
      ▼
Pinecone Vector Storage
      |
      ▼
Document Metadata in PostgreSQL
```

### Agentic RAG Query Flow

```text
User Question
      |
      ▼
LangGraph Workflow
      |
      ▼
Document Retrieval
      |
      ▼
Document Relevance Grading
      |
      ▼
Conditional Decision
      |
      ├── Relevant Documents
      |         |
      |         ▼
      |    Generate Answer
      |
      └── Irrelevant Documents
                |
                ▼
          Rewrite Query
                |
                ▼
          Retrieve Again
                |
                ▼
          Generate Answer
                |
                ▼
         Answer + Sources
```

---

## 🛠️ Technology Stack

| Category | Technologies |
|---|---|
| Frontend | Next.js, React, TypeScript |
| Styling | Tailwind CSS |
| Backend | Python, FastAPI, Pydantic |
| AI Framework | LangChain |
| Workflow Orchestration | LangGraph |
| Embeddings | Google Gemini |
| Vector Database | Pinecone |
| Relational Database | PostgreSQL |
| ORM | SQLAlchemy |
| Database Driver | asyncpg |
| Server | Uvicorn |
| Containerization | Docker, Docker Compose |
| Frontend Deployment | Vercel |
| Backend Deployment | Render |
| Database Hosting | Neon |

---

## 📂 Repository Structure

```text
RAG-Assistant/
│
├── Backend/
│   ├── app/
│   │   ├── main.py
│   │   ├── core/
│   │   ├── db/
│   │   └── ...
│   │
│   ├── requirements.txt
│   ├── Dockerfile
│   └── .dockerignore
│
├── Frontend/
│   ├── app/
│   ├── components/
│   ├── services/
│   ├── public/
│   ├── Dockerfile
│   ├── next.config.ts
│   └── .dockerignore
│
└── docker-compose.yml
```

---

## ⚙️ Local Installation and Setup

### Prerequisites

Make sure you have the following installed:

- Python 3.12+
- Node.js 22+
- npm
- Git
- Docker Desktop (optional, for containerized setup)

You will also need:

- Google AI API key
- Pinecone API key
- Pinecone index
- PostgreSQL database

### 1. Clone the Repository

```bash
git clone https://github.com/Parthsingh14/RAG-Assistant.git

cd RAG-Assistant
```

### 2. Backend Setup

Navigate to the backend directory:

```bash
cd Backend
```

Create a virtual environment:

```bash
python -m venv venv
```

Activate it on Windows:

```powershell
venv\Scripts\activate
```

Install dependencies:

```bash
pip install -r requirements.txt
```

Create a `.env` file inside the `Backend` directory:

```env
DATABASE_URL=postgresql+asyncpg://USERNAME:PASSWORD@HOST:PORT/DATABASE?ssl=require

GOOGLE_API_KEY=your_google_api_key

PINECONE_API_KEY=your_pinecone_api_key

FRONTEND_URL=http://localhost:3000
```

Replace the placeholder values with your actual credentials and database details.

Start the backend server:

```bash
uvicorn app.main:app --reload
```

Backend will be available at:

```text
http://127.0.0.1:8000
```

API documentation:

```text
http://127.0.0.1:8000/docs
```

### 3. Frontend Setup

Open another terminal and navigate to the frontend directory:

```bash
cd Frontend
```

Install dependencies:

```bash
npm install
```

Create a `.env.local` file:

```env
NEXT_PUBLIC_API_URL=http://127.0.0.1:8000
```

Start the development server:

```bash
npm run dev
```

Frontend will be available at:

```text
http://localhost:3000
```

---

## 🐳 Running with Docker

The project includes Dockerfiles for the frontend and backend, along with a Docker Compose configuration.

Make sure Docker Desktop is running.

From the project root directory, run:

```bash
docker compose up --build
```

This starts the application services:

| Service | Local URL / Port |
|---|---|
| Frontend | http://localhost:3000 |
| Backend | http://localhost:8000 |
| API Documentation | http://localhost:8000/docs |
| PostgreSQL | localhost:5433 |

To stop the containers:

```bash
docker compose down
```

To stop the containers without deleting the database volume, use the command above. Avoid `docker compose down -v` unless you intentionally want to delete the persisted Docker database volume.

---

## 🔑 Environment Variables

### Backend

| Variable | Description |
|---|---|
| `DATABASE_URL` | PostgreSQL connection string |
| `GOOGLE_API_KEY` | Google AI API key |
| `PINECONE_API_KEY` | Pinecone API key |
| `FRONTEND_URL` | Frontend origin allowed by CORS |

### Frontend

| Variable | Description |
|---|---|
| `NEXT_PUBLIC_API_URL` | FastAPI backend base URL |

**Important:** Never commit `.env` or `.env.local` files to GitHub. Keep API keys and database credentials private.

---

## 🌐 Deployment Architecture

The application is deployed using separate hosting services.

| Component | Hosting Platform |
|---|---|
| Frontend | Vercel |
| Backend | Render |
| PostgreSQL | Neon |
| Vector Database | Pinecone |
| LLM and Embeddings | Google AI |

### Deployment Flow

```text
                  Vercel
              Next.js Frontend
                     |
                     ▼
                  Render
               FastAPI Backend
                     |
          ┌──────────┴──────────┐
          |                     |
          ▼                     ▼
       Pinecone                Neon
     Vector Storage       PostgreSQL
```

The frontend communicates with the deployed backend through the `NEXT_PUBLIC_API_URL` environment variable.

The backend uses `FRONTEND_URL` to configure CORS for the deployed frontend origin.

---

## 📖 API Documentation

FastAPI provides interactive API documentation through Swagger UI.

**Local:**
http://localhost:8000/docs

**Production:**
https://rag-assistant-backend-9i0h.onrender.com/docs

The backend includes endpoints for:

- Health checks
- Document upload
- Document listing
- Document deletion
- Chat and streaming chat

Refer to the Swagger documentation for the exact endpoint paths, request schemas, and response formats.

---

## 🧠 Key Concepts Implemented

This project demonstrates practical implementation and understanding of:

- Retrieval-Augmented Generation (RAG)
- Agentic RAG architecture
- Document loading and text splitting
- Vector embeddings
- Semantic similarity search
- Vector databases
- Metadata filtering
- Maximum Marginal Relevance (MMR)
- Query rewriting
- Document relevance grading
- LangGraph state, nodes, edges, and conditional routing
- Conversational memory
- Streaming responses
- FastAPI dependency injection
- Asynchronous database operations
- Docker and containerized application deployment

---

## ⚠️ Current Limitations

- Authentication and role-based access control are not implemented.
- LangGraph checkpointing currently uses in-memory storage rather than persistent PostgreSQL-backed checkpoints.
- Automated backend test coverage is not yet implemented.
- The application uses free-tier hosting services, which may have resource and availability limitations.

---

## 🔮 Future Improvements

Potential enhancements for future versions:

- User authentication and authorization.
- Department-level and document-level access control.
- Hybrid search and reranking.
- RAG evaluation using RAGAS.
- LangSmith tracing and monitoring.
- Redis caching.
- Background document ingestion jobs.
- User feedback and answer quality scoring.
- Usage analytics and admin dashboard.

---

## 👨‍💻 Author

**Parth Singh**

- GitHub: https://github.com/Parthsingh14

---

## ⭐ Acknowledgements

Built as a hands-on learning project to explore modern RAG architecture, Agentic AI workflows, backend engineering, vector databases, and full-stack application deployment.

If you find this project useful, consider giving the repository a star.