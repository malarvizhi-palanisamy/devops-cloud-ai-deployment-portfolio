
from qdrant_client import QdrantClient
from qdrant_client.models import Distance, VectorParams

from backend.config import settings


COLLECTION_NAME = "ots_manuals"
VECTOR_SIZE = 768
DISTANCE_METRIC = Distance.COSINE


def get_qdrant():
    """Return a Qdrant client using application settings."""

    return QdrantClient(
        host=settings.QDRANT_HOST,
        port=settings.QDRANT_PORT,
    )


def initialize_qdrant():
    """Create the OTS collection if missing; validate it if present."""

    client = get_qdrant()

    try:
        existing_collections = client.get_collections()

        collection_exists = any(
            collection.name == COLLECTION_NAME
            for collection in existing_collections.collections
        )

        if not collection_exists:
            print(
                f"[QDRANT] Collection '{COLLECTION_NAME}' "
                "does not exist. Creating it..."
            )

            client.create_collection(
                collection_name=COLLECTION_NAME,
                vectors_config=VectorParams(
                    size=VECTOR_SIZE,
                    distance=DISTANCE_METRIC,
                ),
            )

            print(
                f"[QDRANT] Collection '{COLLECTION_NAME}' "
                "created successfully."
            )

            return

        collection_info = client.get_collection(
            collection_name=COLLECTION_NAME
        )

        vectors_config = collection_info.config.params.vectors

        # This application uses one unnamed vector per point.
        if isinstance(vectors_config, dict):
            raise RuntimeError(
                f"[QDRANT] Collection '{COLLECTION_NAME}' uses "
                "named vectors. Expected one unnamed vector."
            )

        if (
            vectors_config.size != VECTOR_SIZE
            or vectors_config.distance != DISTANCE_METRIC
        ):
            raise RuntimeError(
                f"[QDRANT] Incompatible collection configuration. "
                f"Expected size={VECTOR_SIZE}, "
                f"distance={DISTANCE_METRIC.value}; "
                f"found size={vectors_config.size}, "
                f"distance={vectors_config.distance.value}."
            )

        print(
            f"[QDRANT] Collection '{COLLECTION_NAME}' "
            "already exists and configuration is valid."
        )

    finally:
        client.close()
