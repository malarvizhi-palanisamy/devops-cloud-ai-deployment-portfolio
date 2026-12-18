from langchain_qdrant import QdrantVectorStore
from qdrant_client import QdrantClient
from backend.config import settings


def create_qdrant_db(
        documents,
        embeddings
):


    client = QdrantClient(

        host=settings.QDRANT_HOST,

        port=settings.QDRANT_PORT

    )


    vector_db = QdrantVectorStore.from_documents(

        documents,

        embeddings,

        client=client,

        collection_name="ots_manuals"

    )


    return vector_db
