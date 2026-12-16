from fastapi import APIRouter, UploadFile, File, Depends
from sqlalchemy.ext.asyncio import AsyncSession
from pathlib import Path
from fastapi import HTTPException
import shutil
import logging

from app.services.ingestion_service import ingest_documents
from app.db.database import get_db
from app.services import document_service
from app.api.schemas.document import DocumentResponse


logger = logging.getLogger(__name__)

router = APIRouter(
    tags=["Documents"]
)


@router.get("/", response_model = list[DocumentResponse])
async def list_documents(db: AsyncSession = Depends(get_db)):
    documents = await document_service.get_all_documents(db)
    return documents

@router.delete("/{document_id}")
async def remove_document(
    document_id: int,
    db: AsyncSession = Depends(get_db)
):
    deleted = await document_service.delete_document(
        db=db,
        document_id=document_id
    )

    if not deleted:
        raise HTTPException(
            status_code=404,
            detail="Document not found"
        )

    return {
        "message": "Document deleted successfully",
        "document_id": document_id
    }


@router.post("/upload")
async def upload_document(file: UploadFile = File(...)):
    upload_dir = Path("temp_uploads")
    upload_dir.mkdir(exist_ok=True)

    file_path = upload_dir / file.filename
    try:
        with open(file_path, "wb") as buffer:
            shutil.copyfileobj(file.file, buffer)

        stats = await ingest_documents(str(file_path))

        return {
            "message": "Document ingested successfully",
            "document_id": stats["document_id"],
            "filename": stats["filename"],
            "chunks_created": stats["chunks_created"],
            "vectors_stored": stats["vectors_stored"]
        }
    finally:
        file_path.unlink(missing_ok=True)  # Clean up the uploaded file after processing