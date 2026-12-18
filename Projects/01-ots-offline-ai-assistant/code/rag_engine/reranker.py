
from pathlib import Path

from sentence_transformers import CrossEncoder
from langsmith import traceable

MODEL_PATH = Path("/app/models/bge-reranker-base")

reranker_model = None

if MODEL_PATH.is_dir():
    try:
        print("[RERANKER] Loading reranker model...")

        reranker_model = CrossEncoder(
            str(MODEL_PATH),
            max_length=512,
            device="cpu",
        )

        print("[RERANKER] Reranker model loaded.")

    except Exception as exc:
        print(f"[RERANKER] WARNING: Model could not be loaded: {exc}")
else:
    print(
        f"[RERANKER] WARNING: Model not found at {MODEL_PATH}. "
        "Continuing without reranking."
    )

@traceable(name="BGE Reranker")
def rerank_documents(query, documents, top_k=5):
    """Rerank retrieved documents, or preserve retrieval order if unavailable."""

    if not documents:
        return []

    if reranker_model is None:
        print("[RERANKER] Using retrieval order; reranking is unavailable.")
        return documents[:top_k]

    pairs = [
        [query, document.page_content]
        for document in documents
    ]

    scores = reranker_model.predict(pairs)

    scored_documents = []

    for document, score in zip(documents, scores):
        score = float(score)
        document.metadata["rerank_score"] = score
        scored_documents.append((score, document))

    scored_documents.sort(
        key=lambda item: item[0],
        reverse=True,
    )

    return [
        document
        for score, document in scored_documents[:top_k]
    ]
