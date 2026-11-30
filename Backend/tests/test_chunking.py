from pathlib import Path

from app.rag.loaders.pdf_loader import load_pdf
from app.rag.splitters.text_splitter import split_documents

BASE_DIR = Path(__file__).resolve().parent.parent
PDF_PATH = BASE_DIR / "test_data" / "roadmap.pdf"

documents = load_pdf(str(PDF_PATH))
chunks = split_documents(documents)
print(f"\nTotal pages/documents: {len(documents)}")
print(f"Total chunks created: {len(chunks)}")

for i, chunk in enumerate(chunks):
    text = chunk.page_content

    print("\n" + "=" * 70)
    print(f"Chunk Index: {i}")
    print(f"Page Number: {chunk.metadata.get('page')}")
    print(f"Character Length: {len(text)}")

    print(f"\nFirst 150 characters:\n{text[:150]}")
    print(f"\nLast 150 characters:\n{text[-150:]}")

print("\n\nACTUAL OVERLAP BETWEEN CONSECUTIVE CHUNKS")

for i in range(len(chunks) - 1):
    current_text = chunks[i].page_content
    next_text = chunks[i + 1].page_content

    max_overlap = min(300, len(current_text), len(next_text))

    actual_overlap = 0

    for size in range(max_overlap, 0, -1):
        if current_text[-size:] == next_text[:size]:
            actual_overlap = size
            break

    print(
        f"Chunk {i} -> Chunk {i + 1}: "
        f"{actual_overlap} characters overlap"
    )
