import os
from groq import Groq
from dotenv import load_dotenv
import re

load_dotenv()

api_key = os.getenv("GROQ_API_KEY")

if not api_key:
    raise ValueError("GROQ_API_KEY not found in .env")

client = Groq(api_key=api_key)


def generate_answer(query, context):

    context_text = "\n\n".join(
        [
            f"[{i+1}] Source: {item['title']}, "
            f"Chunk: {item['chunk_index']}\n"
            f"Content: {item['text']}"
            for i, item in enumerate(context)
       ]
       )

    prompt = f"""
Answer the user's question using only the provided context.

Citation rules:
1. Cite every factual claim using the source number.
2. Use citations like [1] or [2].
3. Only cite sources provided in the context.
4. If the answer is unavailable, say you don't have enough information.

    Context:
    {context_text}

    Question:
    {query}
"""
    response = client.chat.completions.create(
       model="openai/gpt-oss-20b",
        messages=[
            {
                "role": "user",
                "content": prompt
            }
        ],
        temperature=0.2
    )

    answer = response.choices[0].message.content
    # Validate citation numbers
    valid_ids = set(range(1, len(context) + 1))

    citation_ids = set(
    int(match)
    for match in re.findall(r"(?:\[|【)(\d+)(?:\]|】)", answer)
)

    invalid_ids = citation_ids - valid_ids

    if invalid_ids:
     answer = re.sub(
        r"(?:\[|【)(\d+)(?:\]|】)",
        lambda match: (
            match.group(0)
            if int(match.group(1)) in valid_ids
            else ""
        ),
        answer
    )
    
    
    
    
    usage = response.usage

    token_usage = {
        "prompt_tokens": usage.prompt_tokens,
        "completion_tokens": usage.completion_tokens,
        "total_tokens": usage.total_tokens
    }
    prompt_tokens = usage.prompt_tokens
    completion_tokens = usage.completion_tokens

    input_cost = (prompt_tokens * 0.075) / 1_000_000
    output_cost = (completion_tokens * 0.30) / 1_000_000

    estimated_cost = input_cost + output_cost

   
    

    # Keep only valid cited sources
    sources = []

    for i, item in enumerate(context):
        source_id = i + 1

        if source_id in citation_ids:
            sources.append({
                "source_id": source_id,
                "title": item["title"],
                "source": item.get("source", "unknown"),
                "chunk_index": item["chunk_index"],
                "position": item["position"],
                "section": item["section"],
                "text": item["text"]
            })

    return {
        "answer": answer,
        "sources": sources,
        "token_usage": token_usage,
        "estimated_cost_usd": round(estimated_cost, 10)
    }