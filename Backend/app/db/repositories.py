from uuid import UUID
from sqlalchemy import select, update
from sqlalchemy.ext.asyncio import AsyncSession


from app.db.models import Document , Conversation, Message
from sqlalchemy.sql import func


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

async def create_conversation(db: AsyncSession, title:str| None = None):
    conversation = Conversation(title = title)
    db.add(conversation)
    await db.flush()
    return conversation


async def get_all_conversations(db:AsyncSession):
    result = await db.execute(
        select(Conversation).order_by(Conversation.updated_at.desc())
    )

    return result.scalars().all()


async def get_conversation_by_id(db:AsyncSession , conversation_id: UUID):
    return await db.get(Conversation,conversation_id)

async def save_message(db: AsyncSession,  conversation_id: UUID, role: str, content: str, sources: list[dict] | None = None):
    message = Message(
        conversation_id = conversation_id,
        role = role,
        content = content,
        sources = sources
    )

    db.add(message)

    await db.execute(
        update(Conversation).where(Conversation.id == conversation_id).values(updated_at = func.now())
    )

    await db.flush()
    return message

async def get_conversation_messages(db:AsyncSession, conversation_id: UUID):
    result = await db.execute(
        select(Message).where(Message.conversation_id == conversation_id).order_by(Message.created_at.asc(), Message.id.asc())
    )

    return result.scalars().all()

