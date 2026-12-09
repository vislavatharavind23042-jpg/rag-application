
from app.embeddings import generate_embeddings
from app.vector_db import search_chunks
from app.reranking import rerank_chunks


def retrieve_context(query):
    query_vector = generate_embeddings(
        [query],
        input_type="search_query"
    )[0]

    retrieved_chunks = search_chunks(
        query_vector,
        limit=10
    )

    reranked_results = rerank_chunks(
        query=query,
        chunks=retrieved_chunks,
        top_n=4
    )

    context = []

    for result in reranked_results:
        chunk = retrieved_chunks[result.index]

        context.append({
            "text": chunk.payload["text"],
            "title": chunk.payload["title"],
            "chunk_index": chunk.payload["chunk_index"],
            "source": chunk.payload.get("source", "unknown"),
            "position": chunk.payload.get("position"),
            "section": chunk.payload.get("section", "General"),
            "score": result.relevance_score
        })

    return context
