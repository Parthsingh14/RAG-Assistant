
from sqlalchemy.ext.asyncio import AsyncSession
from app.rag.vectorestore.pinecone_store import PineconeStore

from app.db import repositories


async def create_document(
    db: AsyncSession,
    filename: str,
    vector_document_id: str,
    document_type: str,
    uploaded_by: str | None = None,
    department: str | None = None
):
    try:
        document = await repositories.create_document(
            db=db,
            filename=filename,
            vector_document_id=vector_document_id,
            document_type=document_type,
            uploaded_by=uploaded_by,
            department=department
        )

        await db.commit()
        await db.refresh(document)

        return document

    except Exception:
        await db.rollback()
        raise


async def get_all_documents(db: AsyncSession):
    return await repositories.get_all_documents(db)


async def get_document_by_id(db: AsyncSession, document_id: int):
    return await repositories.get_document_by_id(db, document_id)


async def delete_document(db: AsyncSession, document_id: int):
    try:
        document = await repositories.get_document_by_id(
            db = db,
            document_id=document_id
        )

        if document is None:
            return False

        vector_document_id = document.vector_document_id

        if vector_document_id:
            pinecone_store = PineconeStore()
            pinecone_store.delete_by_document_id(vector_document_id)

        await repositories.delete_document(db=db, document_id=document_id)
        await db.commit()
        return True

    except Exception:
        await db.rollback()
        raise
