from langchain_google_genai import ChatGoogleGenerativeAI
from sqlalchemy import true

class LLMService:
    def __init__(self):
        self.llm = ChatGoogleGenerativeAI(
            model="gemini-2.5-flash",
            temperature=0,
            streaming=True,
        )

    def generate(self,prompt:str):
        return self.llm.invoke(prompt)

    def generate_text(self, prompt: str) -> str:
        response = self.llm.invoke(prompt)
        content = response.content

        if isinstance(content, str):
            return content

        if isinstance(content, list):
            text_parts = [
                block["text"]
                for block in content
                if isinstance(block, dict)
                and block.get("type") == "text"
                and isinstance(block.get("text"), str)
            ]
            return "\n".join(text_parts)

        raise TypeError(
            f"Unexpected LLM response content type: {type(content)}"
        )
