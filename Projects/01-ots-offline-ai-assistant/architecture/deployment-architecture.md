# OTS Offline AI Assistant – Deployment Architecture

## 1. Deployment Overview

The OTS Offline AI Assistant uses Docker Compose to manage its application services locally.

Four services run as Docker containers, while Ollama runs directly on the Windows host machine to provide local LLM inference.

## 2. Deployment Architecture Diagram

```mermaid
flowchart TB
    USER["User / Browser"]

    subgraph WINDOWS["Windows Host Machine"]
        subgraph DOCKER["Docker Compose Environment"]
            FRONTEND["Streamlit Frontend<br/>Port 8501"]
            BACKEND["FastAPI Backend<br/>Port 8000"]
            POSTGRES[("PostgreSQL 16<br/>Port 5432")]
            QDRANT[("Qdrant<br/>Port 6333")]

            FRONTEND --> BACKEND
            BACKEND --> POSTGRES
            BACKEND --> QDRANT
        end

        OLLAMA["Ollama Local LLM<br/>Port 11434<br/>Qwen 2.5 / Llama 3.2"]
        MODELS["Local Embedding & Reranker Models"]
        STORAGE["Docker Persistent Volumes<br/>PostgreSQL and Qdrant"]
    end

    USER -->|"Browser HTTP :8501"| FRONTEND
    BACKEND -->|"host.docker.internal:11434"| OLLAMA
    BACKEND --> MODELS
    POSTGRES --- STORAGE
    QDRANT --- STORAGE
```

## 3. Container Configuration

| Service | Container | Port |
|---|---|---|
| Frontend | ots_frontend | 8501 |
| Backend | ots_backend | 8000 |
| PostgreSQL | ots_postgres | 5432 |
| Qdrant | ots_qdrant | 6333 |

## 4. Host-Based LLM Integration

Ollama runs on the Windows host rather than inside Docker.

The backend container accesses the Ollama service through:

`host.docker.internal:11434`

This allows the application to use locally downloaded LLMs without depending on an external LLM API.

## 5. Persistent Storage

Docker named volumes provide persistent storage for:

- PostgreSQL database data.
- Qdrant vector database data.

The application also uses local development bind mounts for source code, documents and model assets.

## 6. Deployment Characteristics

- Docker Compose orchestration.
- Separate frontend and backend containers.
- PostgreSQL and Qdrant as independent services.
- Host-based Ollama integration.
- Persistent database and vector storage.
- Local development configuration.

**Note:** This describes the current local development deployment. It is not a production cloud deployment architecture.