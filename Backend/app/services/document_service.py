
from sqlalchemy.ext.asyncio import AsyncSession

from app.db import repositories


async def create_document(
    db: AsyncSession,
    filename: str,
    document_type: str,
    uploaded_by: str | None = None,
    department: str | None = None
):
    try:
        document = await repositories.create_document(
            db=db,
            filename=filename,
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
        deleted = await repositories.delete_document(
            db=db,
            document_id=document_id
        )

        if not deleted:
            return False

        await db.commit()
        return True

    except Exception:
        await db.rollback()
        raise
