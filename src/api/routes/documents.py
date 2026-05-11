# src/api/routes/documents.py
from fastapi import APIRouter, UploadFile, File
from pydantic import BaseModel
import uuid

router = APIRouter()


class UploadResponse(BaseModel):
    document_id: str
    filename: str
    message: str


class DocumentInfo(BaseModel):
    id: str
    filename: str
    file_type: str
    created_at: str


class DocumentListResponse(BaseModel):
    documents: list[DocumentInfo]


@router.post("/upload", response_model=UploadResponse)
async def upload_document(file: UploadFile = File(...)):
    # Placeholder implementation
    doc_id = str(uuid.uuid4())
    return UploadResponse(
        document_id=doc_id,
        filename=file.filename or "unknown",
        message="Document uploaded successfully"
    )


@router.get("/", response_model=DocumentListResponse)
async def list_documents():
    # Placeholder implementation
    return DocumentListResponse(documents=[])
