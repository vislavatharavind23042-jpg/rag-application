from app.embeddings import generate_embeddings
from app.vector_db import search_chunks

query = "How do solar panels generate electricity?"

query_vector = generate_embeddings(
    [query],
    input_type="search_query"
)[0]

results = search_chunks(query_vector, limit=10)

for result in results:
    print("\nScore:", result.score)
    print("Title:", result.payload["title"])
    print("Text:", result.payload["text"])