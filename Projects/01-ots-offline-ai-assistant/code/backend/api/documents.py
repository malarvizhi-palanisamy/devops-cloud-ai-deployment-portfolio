import logging

from rag_engine.indexing import index_document_file

import os
import shutil
from datetime import datetime

from fastapi import (
    APIRouter,
    Depends,
    File,
    HTTPException,
    UploadFile
)

from sqlalchemy.orm import Session

from backend.core.permissions import require_admin
from backend.db.database import get_db
from backend.models.document import Document

from backend.schemas.document import (
    DocumentUploadResponse,
    DocumentRejectionRequest
)

router = APIRouter()
logger = logging.getLogger(__name__)

UPLOAD_PATH = "documents"

os.makedirs(
    UPLOAD_PATH,
    exist_ok=True
)


@router.post("/approve/{document_id}")
def approve_document(
    document_id: int,
    current_user=Depends(require_admin),
    db: Session = Depends(get_db),
):
    document = (
        db.query(Document)
        .filter(Document.id == document_id)
        .first()
    )

    if document is None:
        raise HTTPException(
            status_code=404,
            detail="Document not found",
        )

    if document.status == "APPROVED":
        raise HTTPException(
            status_code=400,
            detail="Document is already approved",
        )

    if document.status == "REJECTED":
        raise HTTPException(
            status_code=400,
            detail="Rejected document cannot be approved",
        )

    # Index before committing the APPROVED status.
    # If indexing fails, the record remains in its previous state.
    try:
        indexed_chunks = index_document_file(
            file_path=document.file_path,
            document_id=document.id,
            filename=document.filename,
        )
    except Exception:
        logger.exception(
            "Indexing failed for document ID %s (%s)",
            document.id,
            document.filename,
        )

        raise HTTPException(
            status_code=500,
            detail=(
                "Document approval was not completed because "
                "indexing failed. Check backend logs."
            ),
        )

    document.status = "APPROVED"
    document.approved_by = current_user.username
    document.approved_date = datetime.utcnow()
    document.active = True

    db.commit()
    db.refresh(document)

    return {
        "message": "Document approved and indexed successfully",
        "document_id": document.id,
        "filename": document.filename,
        "status": document.status,
        "approved_by": document.approved_by,
        "indexed_chunks": indexed_chunks,
    }

@router.post(
    "/upload",
    response_model=DocumentUploadResponse
)
def upload_document(
    file: UploadFile = File(...),
    current_user=Depends(require_admin),
    db: Session = Depends(get_db)
):

    path = os.path.join(
        UPLOAD_PATH,
        file.filename
    )

    with open(
        path,
        "wb"
    ) as buffer:

        shutil.copyfileobj(
            file.file,
            buffer
        )

    document = Document(
        filename=file.filename,
        file_path=path,
        uploaded_by=current_user.username,
        status="PENDING",
        active=True
    )

    db.add(document)
    db.commit()
    db.refresh(document)

    return {
        "id": document.id,
        "filename": document.filename,
        "status": document.status,
        "uploaded_by": document.uploaded_by,
        "message": "Document uploaded successfully"
    }

@router.post("/reject/{document_id}")
def reject_document(
    document_id: int,
    request: DocumentRejectionRequest,
    current_user=Depends(require_admin),
    db: Session = Depends(get_db)
):

    document = (
        db.query(Document)
        .filter(
            Document.id == document_id
        )
        .first()
    )

    if document is None:
        raise HTTPException(
            status_code=404,
            detail="Document not found"
        )

    if document.status == "REJECTED":
        raise HTTPException(
            status_code=400,
            detail="Document is already rejected"
        )

    if document.status == "APPROVED":
        raise HTTPException(
            status_code=400,
            detail="Approved document cannot be rejected"
        )

    document.status = "REJECTED"
    document.rejection_reason = request.reason
    document.approved_by = None
    document.approved_date = None
    document.active = False

    db.commit()
    db.refresh(document)

    return {
        "message": "Document rejected successfully",
        "document_id": document.id,
        "status": document.status,
        "rejected_by": current_user.username
    }

@router.get("/")
def list_documents(
    current_user=Depends(require_admin),
    db: Session = Depends(get_db)
):

    documents = (
        db.query(Document)
        .order_by(Document.id)
        .all()
    )

    return [
        {
            "id": document.id,
            "filename": document.filename,
            "revision": document.revision,
            "uploaded_by": document.uploaded_by,
            "status": document.status,
            "approved_by": document.approved_by,
            "upload_date": document.upload_date,
            "approved_date": document.approved_date,
            "rejection_reason": document.rejection_reason,
            "active": document.active
        }
        for document in documents
    ]

@router.get("/{document_id}")
def get_document(
    document_id: int,
    current_user=Depends(require_admin),
    db: Session = Depends(get_db)
):

    document = (
        db.query(Document)
        .filter(
            Document.id == document_id
        )
        .first()
    )

    if document is None:
        raise HTTPException(
            status_code=404,
            detail="Document not found"
        )

    return {
        "id": document.id,
        "filename": document.filename,
        "revision": document.revision,
        "uploaded_by": document.uploaded_by,
        "status": document.status,
        "approved_by": document.approved_by,
        "upload_date": document.upload_date,
        "approved_date": document.approved_date,
        "rejection_reason": document.rejection_reason,
        "active": document.active
    }
