import hashlib
from app.embeddings import generate_embeddings
from app.vector_db import store_chunks

chunks = [
    "Solar energy is a renewable source of electricity.",
    "Solar panels convert sunlight into electrical energy."
]

vectors = generate_embeddings(chunks)

text = " ".join(chunks)
document_id = hashlib.sha256(text.encode("utf-8")).hexdigest()

stored_count = store_chunks(
    chunks=chunks,
    vectors=vectors,
    title="Solar Energy Guide",
    document_id=document_id,
    source="manual_upload"
)

print("Chunks stored:", stored_count)

from app.vector_db import client

results, _ = client.scroll(
    collection_name="rag_documents",
    limit=5,
    with_payload=True,
    with_vectors=False
)

for point in results:
    print("\nPayload:")
    print(point.payload)