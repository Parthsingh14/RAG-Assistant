from app.rag.llm.llm_service import LLMService
from app.graph.state import GraphState


def create_contextualization_node(llm_service: LLMService):

    def contextualize_question(state: GraphState) -> dict:
        question = state["question"]
        messages = state.get("messages", [])

        previous_messages = messages[:-1]

        if not previous_messages:
            return {
                "contextual_question": question
            }

        history = ""

        for message in previous_messages[-10:]:
            history += f"{message.type}: {message.content}\n"


        prompt = f"""You are a question contextualization assistant.

Your task is to rewrite the user's current question into a
standalone question using the conversation history.

Rules:
1. Resolve references such as "it", "its", "they", and "that".
2. Preserve the user's original intent.
3. Do not answer the question.
4. Do not add information that is not supported by the conversation.
5. If the question is already standalone, keep its meaning unchanged.
6. Return only the rewritten question.

Conversation history:
{history}

Current question:
{question}

Standalone question:"""


        response = llm_service.generate_text(prompt)
        contextual_question = response.strip()
        return {
            "contextual_question": contextual_question
        }



    return contextualize_question