from app.graph.state import GraphState

def route_after_grading(state: GraphState) -> str:
    if state["documents_relevant"]:
        return "generate"

    return "rewrite"

MAX_RETRIES = 2

def route_after_rewriting(state: GraphState) -> str:
    if state["retry_count"] < MAX_RETRIES:
        return "retrieve"
    return "fallback"