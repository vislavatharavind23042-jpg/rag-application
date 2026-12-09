
from app.embeddings import generate_embeddings

texts = [
    "Solar energy is a renewable source of electricity.",
    "Solar panels convert sunlight into electrical energy."
]

vectors = generate_embeddings(texts)

print("Total vectors:", len(vectors))
print("Vector dimensions:", len(vectors[0]))
print("First five values:", vectors[0][:5])
