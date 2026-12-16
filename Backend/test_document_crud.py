import asyncio

from app.db.database import AsyncSessionLocal, engine
from app.services.document_service import (
    create_document,
    get_all_documents,
    get_document_by_id,
    delete_document
)


async def main():
    try:
        async with AsyncSessionLocal() as db:

            # 1. Create a document
            document = await create_document(
                db=db,
                filename="test.pdf",
                document_type="pdf",
                uploaded_by="Parth",
                department="Engineering"
            )

            print("Created:", document.id, document.filename)

            # 2. Get all documents
            documents = await get_all_documents(db)
            print("All documents:", len(documents))

            # 3. Get document by ID
            fetched = await get_document_by_id(db, document.id)
            print("Fetched:", fetched.filename if fetched else None)

            # 4. Delete document
            deleted = await delete_document(db, document.id)
            print("Deleted:", deleted)

    finally:
        await engine.dispose()


asyncio.run(main())