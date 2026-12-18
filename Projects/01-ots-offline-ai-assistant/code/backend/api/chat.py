import logging

logger = logging.getLogger(__name__)

from fastapi import APIRouter, Depends, HTTPException

from backend.core.dependencies import get_current_user
from backend.db.database import get_db
from backend.models.document import Document
from backend.schemas.chat import ChatRequest, ChatResponse, ChatSource

from rag_engine.embedding import get_embedding
from rag_engine.pipeline import ask_question
from rag_engine.retriever import get_retriever
from vector_db.qdrant import get_qdrant


router = APIRouter()

# Initialize local retrieval components once per API process.
qdrant_client = get_qdrant()
embedding_model = get_embedding()

NO_MANUALS_ANSWER = (
    "This information is not available "
    "in the approved manuals."
)


@router.post("/chat", response_model=ChatResponse)
def chat(
    request: ChatRequest,
    current_user=Depends(get_current_user),
    db=Depends(get_db)
):
    question = request.question.strip()

    if not question:
        raise HTTPException(
            status_code=400,
            detail="Question cannot be empty."
        )

    try:
        # Read the current approval state from PostgreSQL.
        approved_rows = (
            db.query(Document.id)
            .filter(
                Document.status == "APPROVED",
                Document.active.is_(True)
            )
            .all()
        )

        approved_document_ids = [
            row[0] for row in approved_rows
        ]

        # Do not search Qdrant or call the LLM when no
        # eligible documents exist.
        if not approved_document_ids:
            return ChatResponse(
                answer=NO_MANUALS_ANSWER,
                sources=[]
            )

        active_retriever = get_retriever(
            client=qdrant_client,
            embeddings=embedding_model,
            approved_document_ids=approved_document_ids
        )

        answer, docs = ask_question(
            question=question,
            retriever=active_retriever
        )

        if not docs:
            return ChatResponse(
                answer=NO_MANUALS_ANSWER,
                sources=[]
            )

        # Extract source references from retrieved documents.
        sources = []

        for doc in docs:
            metadata = doc.metadata

            source = ChatSource(
                document_id=metadata.get("document_id"),
                filename=(
                    metadata.get("document_filename")
                    or metadata.get("source")
                    or "Unknown"
                ),
                page_number=metadata.get("page_number"),
                slide_number=metadata.get("slide_number"),
                sheet_name=metadata.get("sheet_name")
            )

            if source not in sources:
                sources.append(source)

        return ChatResponse(
            answer=answer,
            sources=sources
        )

    except HTTPException:
        raise

    except Exception:
        logger.exception("[CHAT ERROR] Failed to process chat request")
        raise HTTPException(
            status_code=503,
            detail=(
                "The OTS assistant could not process your question. "
                "Check backend logs."
            )
        )
