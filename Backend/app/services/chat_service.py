from app.graph.graph import create_graph
from langchain_core.messages import HumanMessage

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