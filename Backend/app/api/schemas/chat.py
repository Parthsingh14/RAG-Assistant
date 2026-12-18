from pydantic import BaseModel

class ChatRequest(BaseModel):
    question: str
    thread_id: str

class Source(BaseModel):
    filename: str | None
    page_number: int | None

class ChatResponse(BaseModel):
    answer: str
    sources: list[Source]

