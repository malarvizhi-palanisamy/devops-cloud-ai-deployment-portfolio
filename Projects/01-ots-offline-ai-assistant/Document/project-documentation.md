# OTS AI Assistant – Project Documentation

## 1. Project Overview

The OTS AI Assistant is an offline document question-answering application built using Retrieval-Augmented Generation (RAG) and Generative AI.

It enables users to ask questions about approved technical documents and receive context-based answers generated using locally hosted language models.

The application combines document processing, semantic search, vector retrieval, reranking and local LLM inference to provide relevant answers while keeping the knowledge base and model inference within the local environment.

**Project Type:** Offline Generative AI / RAG Application  
**Architecture:** Containerized application with local AI inference  
**Deployment:** Docker Compose with Cloudflare Quick Tunnel for temporary public access

## 2. Problem Statement

Technical documentation often contains large amounts of information distributed across multiple manuals and documents.

Finding specific information manually can be time-consuming. General-purpose AI assistants may also produce answers that are not supported by an organization's approved documentation.

The OTS AI Assistant addresses these challenges by:

- Making approved technical documentation searchable through natural-language questions.
- Retrieving relevant document content using semantic search.
- Improving retrieval quality through reranking.
- Generating answers using locally hosted language models.
- Providing a fallback response when the required information is unavailable in the approved knowledge base.

## 3. Project Scope and Objectives

### Objectives

- Develop an offline document question-answering application.
- Implement an end-to-end RAG pipeline.
- Generate semantic embeddings from document content.
- Store and retrieve document embeddings using a vector database.
- Improve retrieval relevance using a reranking model.
- Generate context-grounded responses using local LLMs.
- Restrict retrieval to approved and active documents.
- Evaluate retrieval and response quality.

### Scope

The application covers document ingestion, processing, embedding generation, vector storage, retrieval, reranking, context preparation, answer generation and user interaction through a web interface.

The implementation focuses on local inference rather than depending on external LLM APIs.

## 4. Technologies, Frameworks and Tools

| Category | Technology | Purpose |
|---|---|---|
| Frontend | Streamlit | Web application interface |
| Backend | FastAPI | Application API and processing |
| Programming | Python | Application development |
| RAG Framework | LangChain | Document and retrieval workflows |
| Embedding Model | BAAI BGE Base English v1.5 | Text embedding generation |
| Reranking | BAAI BGE Reranker Base | Retrieval result reranking |
| LLM Runtime | Ollama | Local model inference |
| Language Models | Qwen2.5 / Llama 3.2 | Answer generation |
| Vector Database | Qdrant | Vector storage and similarity search |
| Database | PostgreSQL 16 | Relational application data |
| Containerization | Docker | Application containerization |
| Orchestration | Docker Compose | Multi-container application management |
| Evaluation | DeepEval / RAGAS | RAG quality evaluation |
| Observability | LangSmith | Tracing and debugging |

## 5. System Components and Responsibilities

### 5.1 Streamlit Frontend

Provides the user-facing web interface for accessing the AI assistant, submitting questions and viewing generated responses.

### 5.2 FastAPI Backend

Handles application requests and coordinates the document retrieval and question-answering workflow.

### 5.3 Document Processing

Processes approved documents into smaller text chunks suitable for embedding and retrieval.

### 5.4 Embedding Model

The BAAI BGE Base English v1.5 model converts text chunks into numerical vector representations.

**Embedding dimension:** 768

### 5.5 Qdrant Vector Database

Stores document embeddings and supports semantic similarity search to retrieve relevant content.

### 5.6 BGE Reranker

Re-evaluates retrieved document chunks and improves their relevance to the user's question.

### 5.7 Ollama

Runs language models locally and generates responses using the retrieved context.

### 5.8 PostgreSQL

Provides relational database storage for the application.

## 6. Overall System Architecture

The application consists of a frontend, backend, vector database, relational database and local language-model runtime.

The overall request flow is:

1. User accesses the Streamlit application.
2. Streamlit communicates with the FastAPI backend.
3. The backend processes the user's question.
4. Qdrant retrieves relevant document chunks.
5. The reranking model improves the relevance of retrieved results.
6. Relevant context is prepared for answer generation.
7. Ollama generates a response using the retrieved context.
8. The generated answer is returned to the user.

**Architecture diagram:** `architecture/overall-architecture.png`

## 7. End-to-End Application Workflow

### 7.1 Document Ingestion Workflow

1. Select approved technical documents.
2. Extract and process document text.
3. Split the extracted content into manageable chunks.
4. Generate embeddings using BAAI BGE Base English v1.5.
5. Store embeddings and associated document information in Qdrant.
6. Make the processed knowledge base available for retrieval.

### 7.2 User Question-Answering Workflow

1. User submits a natural-language question through Streamlit.
2. The frontend sends the request to FastAPI.
3. The backend converts the question into an embedding.
4. Qdrant searches for semantically relevant document chunks.
5. Retrieved results are passed through the BGE reranker.
6. The most relevant context is prepared for the LLM.
7. Ollama generates an answer using the supplied context.
8. The response is returned to the frontend.

### 7.3 Fallback Handling

The application restricts retrieval to approved and active documents.

When the required information is not available in the approved manuals, the application uses the fallback response:

"This information is not available in the approved manuals."

**Architecture diagram:** `architecture/technical-pipeline-flow.png`

## 8. Detailed Technical Implementation

### 8.1 Text Chunking

Document content is divided into smaller chunks to support semantic retrieval.

Current configuration:

- Chunk size: 1000
- Chunk overlap: 200

Overlapping chunks help preserve context between consecutive text segments.

### 8.2 Embedding Generation

Model: `BAAI/bge-base-en-v1.5`

The embedding model generates 768-dimensional vectors representing document content and user queries.

The vectors are used for semantic similarity search.

### 8.3 Vector Storage and Retrieval

Vector database: Qdrant

Collection: `ots_manuals`

Distance metric: Cosine similarity

Qdrant stores the document vectors and associated payload information used during retrieval.

### 8.4 Reranking

Model: `BAAI/bge-reranker-base`

The reranker evaluates retrieved document chunks against the user's question to improve relevance before context is passed to the language model.

### 8.5 Local LLM Inference

Ollama is used to run local language models.

Models used in the project:

- Qwen2.5
- Llama 3.2

The selected model generates responses using the retrieved document context.

No external LLM API is required for the local inference workflow.

## 9. Development Challenges and Technical Solutions

### Challenge 1: Retrieving Relevant Document Information

**Problem:** Semantic retrieval may return content that is related to the query but not sufficiently relevant.

**Solution:** Implemented embedding-based retrieval with a BGE reranking stage to improve the relevance of retrieved chunks.

### Challenge 2: Maintaining Answer Grounding

**Problem:** A language model may generate information that is not supported by the available documents.

**Solution:** Designed the workflow around retrieved document context and implemented a fallback response when information is unavailable in approved manuals.

### Challenge 3: Local Model Performance

**Problem:** Running embedding, reranking and LLM inference locally introduces processing latency, particularly with CPU-based inference.

**Solution:** Used local model execution and separated retrieval, reranking and generation stages to support performance analysis and optimization.

### Challenge 4: Evaluating RAG Quality

**Problem:** A response can appear relevant while still containing unsupported information or missing important retrieved context.

**Solution:** Incorporated DeepEval and RAGAS evaluation approaches to assess answer faithfulness, relevance and retrieval quality.

### Challenge 5: Public Demonstration Access

**Problem:** A locally hosted application is not directly accessible to external recruiters.

**Solution:** Used Cloudflare Quick Tunnel to provide temporary public access to the local Streamlit application without purchasing cloud hosting or a domain.

## 10. Evaluation Approach and Results

RAG evaluation is an important part of the project because answer quality depends on both retrieval relevance and response generation.

The project uses DeepEval and RAGAS evaluation approaches.

### Evaluation Metrics

| Metric | Evaluation Purpose |
|---|---|
| Faithfulness | Checks whether the answer is supported by retrieved context |
| Answer Relevancy | Measures how relevant the answer is to the question |
| Contextual Precision | Evaluates the ranking of relevant retrieved context |
| Contextual Recall | Evaluates whether relevant information was retrieved |
| Contextual Relevancy | Measures the relevance of retrieved context |

### Evaluation Strategy

- Evaluate questions with known expected answers.
- Check whether relevant documents are retrieved.
- Assess answer grounding and relevance.
- Test questions whose answers are unavailable in approved documents.
- Compare retrieval and response quality during development.

**Note:** Numerical evaluation scores should be added only after recording and verifying the actual evaluation results.

## 11. Deployment Architecture and Instructions

### Deployment Approach

The application is containerized using Docker Compose and hosted on a local Windows machine.

Cloudflare Quick Tunnel provides temporary public access to the Streamlit frontend.

**Deployment characteristics:**

- Local Docker-based application deployment.
- Local Ollama model inference.
- No external LLM API dependency.
- Temporary public URL through Cloudflare Quick Tunnel.
- No permanent cloud-hosting claim.

### Docker Services and Ports

| Service | Port |
|---|---:|
| Streamlit | 8501 |
| FastAPI | 8000 |
| Qdrant | 6333 |
| PostgreSQL | 5432 |
| Ollama | 11434 |

### Deployment Steps

1. Start Docker Desktop.
2. Start the application using `docker compose up -d`.
3. Verify containers using `docker compose ps`.
4. Test the local application at `http://localhost:8501`.
5. Start Cloudflare Quick Tunnel:

```cmd
cloudflared.exe tunnel --protocol http2 --url http://localhost:8501
```

6. Copy the generated `trycloudflare.com` URL.
7. Verify the application through an external or incognito browser.

### Deployment Availability

The public application remains accessible only while the host machine, Docker services, internet connection and Quick Tunnel process are running.

The Quick Tunnel URL is temporary and may change when a new tunnel is created.

## 12. Application Access and Project Links

**Live Application URL:**  
`[Add verified Cloudflare Quick Tunnel URL]`

**GitHub Repository:**  
`[Add GitHub repository URL]`

**Architecture diagrams:**

- Overall Architecture: `architecture/overall-architecture.png`
- Technical Pipeline Flow: `architecture/technical-pipeline-flow.png`
- User Interface Diagram: `architecture/user-interface-diagram.png`

The live URL should be updated whenever a new Quick Tunnel URL is generated.

## 13. User Interface Workflow

The Streamlit application provides the interface through which users interact with the knowledge base.

The intended user journey is:

1. Access the application through the available URL.
2. Authenticate through the login interface.
3. Navigate the application dashboard.
4. Submit a question about approved technical documentation.
5. View the generated response.

**Architecture diagram:** `architecture/user-interface-diagram.png`

## 14. Project Outcome

The OTS AI Assistant demonstrates an end-to-end offline RAG implementation combining document processing, semantic embeddings, vector search, reranking and local LLM inference.

The project brings together Generative AI, Python backend development, database integration, containerization, local model deployment and RAG evaluation.

It demonstrates practical experience in designing and implementing a document-grounded AI assistant while considering answer quality, retrieval relevance, local inference performance and application accessibility.