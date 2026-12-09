
import os
import re
from groq import Groq
from dotenv import load_dotenv

load_dotenv()

api_key = os.getenv("GROQ_API_KEY")

if not api_key:
    raise ValueError("GROQ_API_KEY not found in .env")

client = Groq(api_key=api_key)


def generate_answer(query, context):

    # Handle empty retrieval results
    if not context:
        return {
            "answer": "I don't have enough information to answer that question.",
            "sources": [],
            "token_usage": {
                "prompt_tokens": 0,
                "completion_tokens": 0,
                "total_tokens": 0
            },
            "estimated_cost_usd": 0
        }

    # Prepare retrieved context
    context_text = "\n\n".join(
        [
            f"[{i + 1}] "
            f"Document: {item['title']}\n"
            f"Section: {item.get('section', 'General')}\n"
            f"Chunk: {item['chunk_index']}\n"
            f"Content: {item['text']}"
            for i, item in enumerate(context)
        ]
    )

    system_prompt = """
You are a careful Retrieval-Augmented Generation (RAG) assistant.

Your task is to answer questions using the provided document excerpts.

STRICT RULES:

1. Use only information explicitly supported by the context.
2. First identify which excerpts are relevant to the question.
3. Ignore excerpts that discuss unrelated topics.
4. Never combine information from unrelated documents to create an answer.
5. Do not assume that the first retrieved excerpt is always relevant.
6. If the context does not contain enough relevant information,
   respond exactly:
   "I don't have enough information to answer that question."
7. Cite every factual claim using the corresponding source number.
8. Use citations like [1], [2], etc.
9. Never invent citations or document information.
10. Keep the answer clear and directly focused on the question.
"""

    user_prompt = f"""
Retrieved document excerpts:

{context_text}

User question:
{query}

Answer using only relevant excerpts.
If none of the excerpts provide sufficient evidence, say that
you don't have enough information.
"""

    response = client.chat.completions.create(
        model="openai/gpt-oss-20b",
        messages=[
            {
                "role": "system",
                "content": system_prompt
            },
            {
                "role": "user",
                "content": user_prompt
            }
        ],
        temperature=0.2
    )

    answer = response.choices[0].message.content or ""

    # Extract and validate citation numbers
    valid_ids = set(range(1, len(context) + 1))

    citation_ids = set(
        int(match)
        for match in re.findall(
            r"(?:\[|【)(\d+)(?:\]|】)",
            answer
        )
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

    # Recalculate citations after validation
    citation_ids = {
        int(match)
        for match in re.findall(
            r"\[(\d+)\]",
            answer
        )
        if int(match) in valid_ids
    }

    # Token usage
    usage = response.usage

    token_usage = {
        "prompt_tokens": usage.prompt_tokens,
        "completion_tokens": usage.completion_tokens,
        "total_tokens": usage.total_tokens
    }

    prompt_tokens = usage.prompt_tokens
    completion_tokens = usage.completion_tokens

    # Approximate cost estimate
    input_cost = (prompt_tokens * 0.075) / 1_000_000
    output_cost = (completion_tokens * 0.30) / 1_000_000

    estimated_cost = input_cost + output_cost

    # Return only sources cited in the answer
    sources = []

    for i, item in enumerate(context):
        source_id = i + 1

        if source_id in citation_ids:
            sources.append({
                "source_id": source_id,
                "title": item["title"],
                "source": item.get("source", "unknown"),
                "chunk_index": item["chunk_index"],
                "position": item.get("position"),
                "section": item.get("section", "General"),
                "text": item["text"]
            })

    return {
        "answer": answer,
        "sources": sources,
        "token_usage": token_usage,
        "estimated_cost_usd": round(estimated_cost, 10)
    }
