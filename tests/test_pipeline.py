from app.retrieval import retrieve_context

query = "How do solar panels generate electricity?"

results = retrieve_context(query)

print("\nFinal retrieved context:\n")

for result in results:
    print("Title:", result["title"])
    print("Chunk index:", result["chunk_index"])
    print("Rerank score:", result["score"])
    print("Text:", result["text"])
    print("-" * 50)