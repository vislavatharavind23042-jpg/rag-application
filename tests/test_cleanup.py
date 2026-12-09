from app.vector_db import client

results, _ = client.scroll(
    collection_name="rag_documents",
    limit=100,
    with_payload=True,
    with_vectors=False
)

old_ids = []

for point in results:
    if "source" not in point.payload:
        old_ids.append(point.id)

print("Old records found:", len(old_ids))
print("IDs:", old_ids)
from qdrant_client.models import PointIdsList

if old_ids:
    client.delete(
        collection_name="rag_documents",
        points_selector=PointIdsList(points=old_ids),
        wait=True
    )

    print("Deleted old records:", len(old_ids))
else:
    print("No old records to delete.")