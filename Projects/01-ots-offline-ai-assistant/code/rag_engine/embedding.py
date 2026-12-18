
from pathlib import Path

from langchain_huggingface import HuggingFaceEmbeddings


MODEL_PATH = Path(
    "/app/hf-cache/models--BAAI--bge-base-en-v1.5/"
    "snapshots/a5beb1e3e68b9ab74eb54cfd186867f64f240e1a"
)


def get_embedding():
    if not MODEL_PATH.is_dir():
        raise FileNotFoundError(
            f"Local embedding model not found: {MODEL_PATH}"
        )

    return HuggingFaceEmbeddings(
        model_name=str(MODEL_PATH),
        model_kwargs={
            "device": "cpu",
            "local_files_only": True,
        },
        encode_kwargs={
            "normalize_embeddings": True,
        },
    )
