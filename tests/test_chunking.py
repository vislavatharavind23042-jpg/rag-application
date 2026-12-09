
from app.chunking import split_text

sample_text = """
Retrieval Augmented Generation (RAG) combines
information retrieval with large language models.

It retrieves relevant information from documents
and uses that information to generate answers.

Chunking divides large documents into smaller pieces.
These pieces are stored and retrieved when required.
""" * 20

chunks = split_text(sample_text)

print("Total chunks:", len(chunks))

for i, chunk in enumerate(chunks):
    print(f"\nChunk {i + 1}:")
    print(chunk)
