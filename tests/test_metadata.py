
from app.vector_db import client

results, next_page = client.scroll(
    collection_name="rag_documents",
    scroll_filter=None,
    limit=100,
    with_payload=True,
    with_vectors=False
)

for point in results:
    payload = point.payload

    if payload.get("title") == "Electric_Vehicles_Test":
        print("\nDocument:", payload.get("title"))
        print("Chunk:", payload.get("chunk_index"))
        print("Source:", payload.get("source"))
        print("Position:", payload.get("position"))
        print("Section:", payload.get("section"))
        print("Text:", payload.get("text"))
