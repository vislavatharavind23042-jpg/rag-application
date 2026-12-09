
import os
from dotenv import load_dotenv
from qdrant_client import QdrantClient
from qdrant_client.models import (
    Distance,
    VectorParams,
    PointStruct,
    Filter,
    FieldCondition,
    MatchValue
)
from uuid import uuid4


load_dotenv()

QDRANT_URL = os.getenv("QDRANT_URL")
QDRANT_API_KEY = os.getenv("QDRANT_API_KEY")

client = QdrantClient(
    url=QDRANT_URL,
    api_key=QDRANT_API_KEY,
    timeout=60,
    check_compatibility=False
)


def test_connection():
    return client.get_collections()


def create_collection():
    collection_name = "rag_documents"

    if not client.collection_exists(collection_name):
        client.create_collection(
            collection_name=collection_name,
            vectors_config=VectorParams(
                size=1024,
                distance=Distance.COSINE
            )
        )

    client.create_payload_index(
        collection_name=collection_name,
        field_name="document_id",
        field_schema="keyword",
        wait=True
    )

    return collection_name


def document_exists(document_id):
    results, next_page = client.scroll(
        collection_name="rag_documents",
        scroll_filter=Filter(
            must=[
                FieldCondition(
                    key="document_id",
                    match=MatchValue(value=document_id)
                )
            ]
        ),
        limit=1,
        with_payload=True,
        with_vectors=False
    )

    return len(results) > 0


def store_chunks(
    chunks,
    vectors,
    title,
    document_id,
    source,
    positions,
    sections
):
    if document_exists(document_id):
        return 0

    points = []

    for i, (chunk, vector, position, section) in enumerate(
        zip(chunks, vectors, positions, sections)
    ):
        points.append(
            PointStruct(
                id=str(uuid4()),
                vector=vector,
                payload={
                    "text": chunk,
                    "title": title,
                    "document_id": document_id,
                    "chunk_index": i,
                    "source": source,
                    "position": position,
                    "section": section
                }
            )
        )

    client.upsert(
        collection_name="rag_documents",
        points=points
    )

    return len(points)


def search_chunks(query_vector, limit=10):
    results = client.query_points(
        collection_name="rag_documents",
        query=query_vector,
        limit=limit,
        with_payload=True
    )

    return results.points
