from datetime import datetime

from pydantic import BaseModel


class DocumentUploadResponse(BaseModel):

    id: int
    filename: str
    status: str
    uploaded_by: str
    message: str


class DocumentInfo(BaseModel):

    id: int
    filename: str
    revision: str | None = None
    uploaded_by: str
    status: str
    approved_by: str | None = None
    upload_date: datetime
    approved_date: datetime | None = None
    rejection_reason: str | None = None
    active: bool


class DocumentApprovalResponse(BaseModel):

    message: str
    document_id: int
    status: str
    approved_by: str


class DocumentRejectionRequest(BaseModel):

    reason: str


class DocumentRejectionResponse(BaseModel):

    message: str
    document_id: int
    status: str
    rejected_by: str


class DeleteDocumentResponse(BaseModel):

    message: str
