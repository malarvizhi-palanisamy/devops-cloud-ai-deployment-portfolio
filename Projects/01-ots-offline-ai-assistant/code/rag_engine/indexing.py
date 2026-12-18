from pathlib import Path
from uuid import NAMESPACE_URL, uuid5

from langchain_qdrant import QdrantVectorStore

from rag_engine.chunking import split_documents
from rag_engine.document_loader import load_document
from rag_engine.embedding import get_embedding
from vector_db.qdrant import get_qdrant


COLLECTION_NAME = "ots_manuals"


def index_document_file(
    file_path: str,
    document_id: int,
    filename: str,
) -> int:
    """Load, chunk, embed, and index one approved document.

    The existing Qdrant collection is reused. Deterministic point IDs
    make retries idempotent for the same document and chunk positions.
    """

    path = Path(file_path)

    if not path.is_absolute():
        path = Path("/app") / path

    path = path.resolve()

    if not path.is_file():
        raise FileNotFoundError(
            f"Document file does not exist: {path}"
        )

    # Load and split using the existing project components.
    documents = load_document(str(path))

    if not documents:
        raise ValueError(
            f"No extractable text found in document: {filename}"
        )

    chunks = split_documents(documents)

    if not chunks:
        raise ValueError(
            f"No chunks were generated for document: {filename}"
        )

    # Attach stable document-level metadata.
    point_ids = []

    for chunk_number, chunk in enumerate(chunks, start=1):
        chunk.metadata["source"] = filename
        chunk.metadata["file_path"] = str(path)
        chunk.metadata["document_id"] = document_id
        chunk.metadata["document_filename"] = filename
        chunk.metadata["chunk_id"] = chunk_number

        # Stable ID: retrying the same document/chunk overwrites
        # its existing point instead of creating a duplicate.
        point_id = uuid5(
            NAMESPACE_URL,
            f"ots-ai-assistant:document:{document_id}:chunk:{chunk_number}",
        )
        point_ids.append(str(point_id))

    client = get_qdrant()

    # Fail safely if the existing collection is missing.
    # Do not create, reset, or delete the collection here.
    client.get_collection(COLLECTION_NAME)

    embeddings = get_embedding()

    vector_store = QdrantVectorStore(
        client=client,
        collection_name=COLLECTION_NAME,
        embedding=embeddings,
    )

    vector_store.add_documents(
        documents=chunks,
        ids=point_ids,
    )

    return len(chunks)
