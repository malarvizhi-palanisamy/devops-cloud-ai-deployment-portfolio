# OTS Offline AI Assistant – High-Level Architecture

## 1. Project Overview

The OTS Offline AI Assistant is a document-based Question Answering system built using Retrieval-Augmented Generation (RAG).

It allows authenticated users to ask questions about approved documents and receive context-aware answers using locally hosted Large Language Models (LLMs).

The application is designed to perform document retrieval and answer generation without relying on external LLM APIs.

## 2. Architecture Diagram

```mermaid
flowchart TB
    USER["User"] --> FRONTEND["Streamlit Frontend"]

    FRONTEND -->|"HTTP REST API"| BACKEND["FastAPI Backend"]

    BACKEND --> AUTH["Authentication & Authorization"]
    AUTH --> POSTGRES[("PostgreSQL 16")]

    BACKEND --> INGEST["Document Ingestion Pipeline"]
    INGEST --> LOADER["Document Loader"]
    LOADER --> CHUNK["Text Chunking"]
    CHUNK --> EMBED["BGE Embedding Model"]
    EMBED --> QDRANT[("Qdrant Vector Database")]

    BACKEND --> RETRIEVAL["RAG Retrieval Pipeline"]
    RETRIEVAL --> QUERY["Query Embedding"]
    QUERY --> QDRANT
    QDRANT --> RERANK["BGE Reranker"]
    RERANK --> LLM["Ollama Local LLM"]
    LLM --> RESPONSE["Generated Answer"]
    RESPONSE --> FRONTEND

    BACKEND -.-> LANGSMITH["LangSmith Tracing"]
    RETRIEVAL -.-> LANGSMITH
```

## 3. Component Responsibilities

| Component | Technology | Responsibility |
|---|---|---|
| Frontend | Streamlit | User interface and interaction |
| Backend | FastAPI | API endpoints and application logic |
| Authentication | JWT | User authentication and authorization |
| Relational Database | PostgreSQL 16 | User and application data |
| Vector Database | Qdrant | Document vector storage and similarity search |
| Embedding Model | BAAI BGE Base | Convert text into vector representations |
| Reranker | BGE Reranker Base | Improve retrieved context relevance |
| Local LLM | Ollama with Qwen 2.5 / Llama 3.2 | Generate context-aware answers |
| Tracing | LangSmith | RAG execution tracing and debugging |
| Evaluation | DeepEval / RAGAS | RAG quality evaluation |

## 4. Application Flow

1. User accesses the Streamlit frontend.
2. Frontend communicates with the FastAPI backend.
3. Backend validates authentication and permissions.
4. Documents are loaded, processed and divided into chunks.
5. Embeddings are generated and stored in Qdrant.
6. User submits a question.
7. The question is converted into an embedding.
8. Qdrant retrieves relevant document chunks.
9. The reranker improves the relevance of retrieved chunks.
10. The local LLM generates an answer using the retrieved context.
11. The answer is returned to the frontend.

## 5. Key Architecture Characteristics

- Retrieval-Augmented Generation (RAG).
- Locally hosted LLM inference using Ollama.
- Vector-based document retrieval.
- JWT-based authentication.
- Approved and active document filtering.
- Context-aware answer generation.
- RAG evaluation and tracing support.

**Note:** This architecture represents the application's logical design. Deployment details, including Docker containers and host-based Ollama, are documented separately.