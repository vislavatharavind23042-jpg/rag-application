
import os
import cohere
from dotenv import load_dotenv

load_dotenv()

api_key = os.getenv("COHERE_API_KEY")

if not api_key:
    raise ValueError("COHERE_API_KEY not found in .env")

client = cohere.ClientV2(api_key=api_key)

def generate_embeddings(texts: list[str], input_type="search_document"):

    response = client.embed(
        texts=texts,
        model="embed-v4.0",
        input_type=input_type,
        output_dimension=1024,
        embedding_types=["float"]
    )

    return response.embeddings.float
