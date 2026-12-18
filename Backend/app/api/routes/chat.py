from fastapi import APIRouter, Depends, HTTPException
from uuid import UUID

from sqlalchemy.ext.asyncio import AsyncSession

from app.api.schemas.chat import ChatRequest, ChatResponse
from app.services.chat_service import ChatService
from app.db.database import get_db
from app.db import repositories

from fastapi.responses import StreamingResponse

import json

router = APIRouter(
    tags=["Chats"]
)

chat_service = ChatService()

@router.post("/", response_model=ChatResponse)
async def chat(request: ChatRequest, db:AsyncSession = Depends(get_db)):
    conversation_id = UUID(request.thread_id)
    conversation = await repositories.get_conversation_by_id(db=db,conversation_id=conversation_id)
    if conversation is None:
        raise HTTPException(
            status_code = 404,
            details = "Conversation not found"
        )

    await repositories.save_message(db = db, conversation_id=conversation_id, role="user", content=request.question)

    try:
        result = chat_service.get_answer(
            request.question,
            request.thread_id
        )

        await repositories.save_message(db=db, conversation_id=conversation_id, role="assistant", content=result["answer"], sources=result.get("sources", []))

        await db.commit()
        return result
    except Exception:
        await db.rollback()
        raise


@router.post("/stream")
async def chat_stream(request: ChatRequest, db: AsyncSession = Depends(get_db)):
    try:
        conversation_id = UUID(request.thread_id)
    except ValueError:
        raise HTTPException(
            status_code = 400,
            details = "Invalid conversaiton ID"
        )

    conversation = await repositories.get_conversation_by_id(db=db, conversation_id=conversation_id)
    if conversation is None:
        raise HTTPException(
            status_code=404,
            detail="Conversation not found",
        )

    await repositories.save_message(
        db=db,
        conversation_id=conversation_id,
        role="user",
        content=request.question,
    )

    await db.commit()
    
    async def event_generator():
        answer_parts = []
        sources = []

        try:
            async for event in chat_service.stream_answer(
                request.question,
                request.thread_id
            ):
                if event["type"] == "token":
                    answer_parts.append(event["text"])
                elif event["type"] == "sources":
                    sources = event["sources"]

                yield f"data; {json.dumps(event)}\n\n"

            completed_answer = "".join(answer_parts)

            await repositories.save_message(
                db=db,
                conversation_id=conversation_id,
                role="assistant",
                content= completed_answer,
                sources=sources
            )

            await db.commit()
        except Exception:
            await db.rollback()
            raise


    return StreamingResponse(
                event_generator(),
                media_type="text/event-stream"
            )