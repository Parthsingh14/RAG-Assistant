from uuid import UUID

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.ext.asyncio import AsyncSession

from app.db.database import get_db
from app.db import repositories
from app.api.schemas.conversation import (
    ConversationCreate,
    ConversationResponse,
)
from app.api.schemas.conversation import MessageResponse
router = APIRouter(
    tags=["Conversations"]
)


@router.post("/", response_model=ConversationResponse)
async def create_new_conversation(
    request: ConversationCreate,
    db: AsyncSession = Depends(get_db),
):
    conversation = await repositories.create_conversation(
        db,
        title=request.title,
    )

    await db.commit()
    await db.refresh(conversation)

    return conversation


@router.get("/", response_model=list[ConversationResponse])
async def get_conversations(
    db: AsyncSession = Depends(get_db),
):
    conversations = await repositories.get_all_conversations(db)
    return conversations

@router.get(
    "/{conversation_id}/messages",
    response_model=list[MessageResponse],
)
async def get_conversation_messages(
    conversation_id: UUID,
    db: AsyncSession = Depends(get_db),
):
    conversation = await repositories.get_conversation_by_id(
        db,
        conversation_id,
    )

    if conversation is None:
        raise HTTPException(
            status_code=404,
            detail="Conversation not found",
        )

    messages = await repositories.get_conversation_messages(
        db,
        conversation_id,
    )

    return messages