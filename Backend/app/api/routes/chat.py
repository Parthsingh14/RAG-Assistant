from fastapi import APIRouter
from app.api.schemas.chat import ChatRequest, ChatResponse
from app.services.chat_service import ChatService

from fastapi.responses import StreamingResponse

import json

router = APIRouter(
    tags=["Chats"]
)

chat_service = ChatService()

@router.post("/", response_model=ChatResponse)
def chat(request: ChatRequest):
    result = chat_service.get_answer(
        request.question,
        request.thread_id
        )

    return result


@router.post("/stream")
def chat_stream(request: ChatRequest):
    def event_generator():
        for event in chat_service.stream_answer(
            request.question,
            request.thread_id
        ):
            yield f"data: {json.dumps(event)}\n\n"

    return StreamingResponse(
        event_generator(),
        media_type="text/event-stream"
    )