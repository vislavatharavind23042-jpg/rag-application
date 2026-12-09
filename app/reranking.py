import os
import cohere
from dotenv import load_dotenv

load_dotenv()

api_key = os.getenv("COHERE_API_KEY")

client = cohere.ClientV2(api_key=api_key)


def rerank_chunks(query, chunks, top_n=4):

    documents = [chunk.payload["text"] for chunk in chunks]

    response = client.rerank(
        model="rerank-v3.5",
        query=query,
        documents=documents,
        top_n=top_n
    )

    return response.results