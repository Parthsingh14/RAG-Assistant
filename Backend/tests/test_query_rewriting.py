
from dotenv import load_dotenv

load_dotenv()

from app.graph.rewriting import create_rewriting_node
from app.rag.llm.llm_service import LLMService
from app.services.retrieval_service import RetrievalService


# Initialize existing services
llm_service = LLMService()
retrieval_service = RetrievalService()

# Create the rewriting node
rewrite_node = create_rewriting_node(llm_service)

questions = [
    "Who is the Prime Minister of Pakistan?"
]

for question in questions:

    print("\n" + "=" * 70)
    print(f"ORIGINAL QUESTION: {question}")
    print("=" * 70)

    # Step 1: Retrieve using original question
    original_results = retrieval_service.retrieve(
        question,
        top_k=5
    )

    print("\n--- ORIGINAL RETRIEVAL ---")

    for i, result in enumerate(original_results, start=1):
        print(
            f"\nRank: {i} | Score: {result['score']}"
        )
        print(f"File: {result['filename']}")
        print(f"Chunk: {result['chunk_index']}")
        print(f"Text: {result['text'][:250]}")

    # Step 2: Run the rewriting node
    state = {
        "question": question,
        "documents": original_results,
        "retry_count": 0,
    }

    rewritten_state = rewrite_node(state)
    rewritten_question = rewritten_state["rewritten_question"]

    print("\n--- QUERY REWRITING ---")
    print(f"Rewritten question: {rewritten_question}")

    # Step 3: Retrieve using rewritten question
    rewritten_results = retrieval_service.retrieve(
        rewritten_question,
        top_k=5
    )

    print("\n--- REWRITTEN RETRIEVAL ---")

    for i, result in enumerate(rewritten_results, start=1):
        print(
            f"\nRank: {i} | Score: {result['score']}"
        )
        print(f"File: {result['filename']}")
        print(f"Chunk: {result['chunk_index']}")
        print(f"Text: {result['text'][:250]}")
