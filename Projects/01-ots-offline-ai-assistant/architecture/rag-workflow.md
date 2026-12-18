# RAG Workflow Architecture

## Overview

The OTS Offline AI Assistant uses a Retrieval-Augmented Generation (RAG) workflow to answer questions using approved and active documents.

The workflow retrieves relevant document content, reranks the results, and sends the selected context to a locally hosted Large Language Model (LLM).

## RAG Workflow

```mermaid
flowchart TD
    A["User Uploads Document"] --> B["Document Loader"]
    B --> C["Text Extraction"]
    C --> D["Text Chunking"]
    D --> E["BGE Embedding Model"]
    E --> F[("Qdrant Vector Database")]

    G["User Asks a Question"] --> H["Query Embedding"]
    H --> I["Vector Search"]
    F --> I
    I --> J["Approved & Active Document Filtering"]
    J --> K["BGE Reranker"]
    K --> L{"Relevant Context Found?"}

    L -->|Yes| M["Build Context"]
    M --> N["Ollama Local LLM"]
    N --> O["Generate Answer"]
    O --> P["Display Answer"]

    L -->|No| Q["Fallback Response"]
    Q --> P
```

## Workflow Explanation

### 1. Document Ingestion
- Documents are loaded and their text is extracted.
- Extracted content is divided into smaller chunks.
- Chunk size: 1,000 characters.
- Chunk overlap: 200 characters.

### 2. Embedding Generation
- The BAAI BGE Base English v1.5 model generates vector embeddings.
- Embeddings represent the semantic meaning of document chunks.

### 3. Vector Storage
- Embeddings and associated metadata are stored in Qdrant.
- The Qdrant collection used by the project is `ots_manuals`.

### 4. Query Processing
- The user's question is converted into an embedding.
- Qdrant performs similarity-based retrieval.
- Retrieval is restricted to approved and active documents.

### 5. Reranking
- The BGE Reranker Base model evaluates and reranks retrieved results.
- More relevant document chunks are selected for the answer-generation stage.

### 6. Answer Generation
- Retrieved context is passed to a locally hosted LLM through Ollama.
- The model generates an answer grounded in the retrieved context.

### 7. Fallback Handling
If relevant information is unavailable in the approved manuals, the application returns:

> This information is not available in the approved manuals.

## Models and Technologies

| Component | Technology |
|---|---|
| Embedding | BAAI BGE Base English v1.5 |
| Reranking | BGE Reranker Base |
| Vector Database | Qdrant |
| LLM Runtime | Ollama |
| LLM Models | Qwen 2.5, Llama 3.2 |
| Backend | FastAPI |

## Design Considerations

- Local model execution supports offline answer generation.
- Approved and active document filtering helps control the information used for retrieval.
- Reranking improves the relevance of retrieved context.
- A fallback response avoids generating an unsupported answer when relevant information is unavailable.
