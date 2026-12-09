from app.embeddings import generate_embeddings
from app.vector_db import search_chunks
from app.reranking import rerank_chunks

query = "How do solar panels generate electricity?"

# Step 1: Convert question into embedding
query_vector = generate_embeddings(
    [query],
    input_type="search_query"
)[0]

# Step 2: Retrieve top 10 chunks
retrieved_chunks = search_chunks(query_vector, limit=10)

# Step 3: Rerank retrieved chunks
reranked_results = rerank_chunks(
    query=query,
    chunks=retrieved_chunks,
    top_n=4
)

# Step 4: Display reranked results
for result in reranked_results:
    print("\nRerank score:", result.relevance_score)
    print("Text:", retrieved_chunks[result.index].payload["text"])