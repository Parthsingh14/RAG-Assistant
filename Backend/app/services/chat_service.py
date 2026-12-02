from app.graph.graph import create_graph
from langchain_core.messages import AIMessageChunk, HumanMessage

class ChatService:
    def __init__(self):
        self.graph = create_graph()

    def get_answer(self,question:str, thread_id:str):

        config = {
            "configurable" : {
                "thread_id": thread_id
            }
        }

        results = self.graph.invoke(
            {
                "question": question,
                "messages": [
                    HumanMessage(content=question)
                ],
                "retry_count": 0,
                "rewritten_question": "",
            },
            config=config
        )

        
        snapshot = self.graph.get_state(config)

        print("\n--- Conversation History ---")

        for message in snapshot.values.get("messages", []):
            print(f"{message.type}: {message.content}")
            print("Contextual question:",snapshot.values.get("contextual_question"))


        return {
            "answer": results["answer"],
            "sources": results.get("sources", [])
        }

    def stream_answer(self, question:str, thread_id:str):
        config = {
            "configurable" : {
                "thread_id": thread_id
            }
        }

        for message, metadata in self.graph.stream(
            {
                "question": question,
                "messages": [
                    HumanMessage(content=question)
                ],
                "retry_count": 0,
                "rewritten_question": "",
            },
            config=config,
            stream_mode = "messages"
        ) :
            if metadata.get("langgraph_node") != "generate":
                continue

            if not isinstance(message, AIMessageChunk):
                continue

            content = message.content
            if isinstance(content, str):
                text = content
            elif isinstance(content, list):
                text = "".join(
                    block.get("text", "")
                    for block in content
                    if isinstance(block, dict) and block.get("type") == "text"
                )
            else:
                text = ""

            if text:
                yield text