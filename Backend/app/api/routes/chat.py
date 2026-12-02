from fastapi import APIRouter
from app.api.schemas.chat import ChatRequest, ChatResponse
from app.services.chat_service import ChatService

from fastapi.responses import StreamingResponse

router = APIRouter()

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
        for chunk in chat_service.stream_answer(
            request.question,
            request.thread_id
        ):
            yield f"data: {chunk}\n\n"

    return StreamingResponse(
        event_generator(),
        media_type="text/event-stream"
    )