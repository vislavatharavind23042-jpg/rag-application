

from app.llm import generate_answer
from app.retrieval import retrieve_context

query = "How do solar panels generate electricity?"

# Retrieve relevant context
context = retrieve_context(query)

# Generate answer using Groq
answer = generate_answer(query, context)


print("Generated Answer:\n")
print(answer["answer"])

print("\nSources:\n")

for source in answer["sources"]:
    print("Source ID:", source["source_id"])
    print("Title:", source["title"])
    print("Chunk:", source["chunk_index"])
    print("Text:", source["text"])
    print("-" * 40)
    
print(answer["token_usage"])
print(answer["estimated_cost_usd"])