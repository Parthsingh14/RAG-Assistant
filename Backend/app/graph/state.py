from typing import TypedDict, Annotated

from langchain_core.messages import AnyMessage
from langgraph.graph.message import add_messages

class RetrievedDocument(TypedDict):
    id: str
    score: float
    document_id: str | None
    filename: str | None
    page_number: int | None
    chunk_index: int | None
    text: str | None


class GraphState(TypedDict, total=False):
    question: str
    messages: Annotated[list[AnyMessage],add_messages]
    documents: list[RetrievedDocument]
    documents_relevant: bool
    rewritten_question: str
    answer: str
    sources: list[dict]
    retry_count: int
    contextual_question: str