
from qdrant_client.models import Filter, FieldCondition, MatchAny
from langchain_qdrant import QdrantVectorStore


def get_retriever(client, embeddings, approved_document_ids):
    if not approved_document_ids:
        raise ValueError("No approved active documents are available.")

    db = QdrantVectorStore(
        client=client,
        collection_name="ots_manuals",
        embedding=embeddings
    )

    approved_filter = Filter(
        must=[
            FieldCondition(
                key="metadata.document_id",
                match=MatchAny(any=approved_document_ids)
            )
        ]
    )

    return db.as_retriever(
        search_type="similarity",
        search_kwargs={
            "k": 10,
            "filter": approved_filter
        }
    )
