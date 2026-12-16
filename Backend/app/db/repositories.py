
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.db.models import Document


async def create_document(
    db: AsyncSession,
    filename: str,
    vector_document_id: str,
    document_type: str,
    uploaded_by: str | None = None,
    department: str | None = None
):
    document = Document(
        filename=filename,
        vector_document_id = vector_document_id,
        document_type=document_type,
        uploaded_by=uploaded_by,
        department=department
    )

    db.add(document)
    await db.flush()

    return document


async def get_all_documents(db: AsyncSession):
    result = await db.execute(
        select(Document).order_by(Document.created_at.desc())
    )

    return result.scalars().all()


async def get_document_by_id(db: AsyncSession, document_id: int):
    return await db.get(Document, document_id)


async def delete_document(db: AsyncSession, document_id: int):
    document = await db.get(Document, document_id)

    if document is None:
        return False

    await db.delete(document)

    return True
