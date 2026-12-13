
import json
import os

from dotenv import load_dotenv
from google import genai
from google.genai import types
from hybrid_search import hybrid_search

load_dotenv()

client = genai.Client(
    api_key=os.getenv("GEMINI_API_KEY")
)


def rerank(query, chunks, top_k=5):

    if not chunks:
        return []

    candidates = [
        {
            "index": i,
            "page": chunk["page_number"],
            "text": chunk["text"][:1000]
        }
        for i, chunk in enumerate(chunks)
    ]

    prompt = f"""
Rank these document chunks by relevance to the question.

Question: {query}

Chunks:
{json.dumps(candidates, ensure_ascii=False)}

Return ranked_indices containing every chunk index exactly once,
from most relevant to least relevant.
"""

    response = client.models.generate_content(
        model="gemini-3.5-flash-lite",
        contents=prompt,
        config=types.GenerateContentConfig(
            response_mime_type="application/json",
            response_schema={
                "type": "OBJECT",
                "properties": {
                    "ranked_indices": {
                        "type": "ARRAY",
                        "items": {"type": "INTEGER"}
                    }
                },
                "required": ["ranked_indices"]
            }
        )
    )

    print("Gemini response:", repr(response.text))

    if not response.text or not response.text.strip():
        print("Empty response received from Gemini.")
        if response.candidates:
            print("Candidates:", response.candidates)
        return []

    result = json.loads(response.text)
    ranked_indices = result.get("ranked_indices", [])

    valid_indices = []

    for index in ranked_indices:
        if (
            isinstance(index, int)
            and 0 <= index < len(chunks)
            and index not in valid_indices
        ):
            valid_indices.append(index)

    valid_indices.extend(
        i for i in range(len(chunks)) if i not in valid_indices
    )

    return [chunks[i] for i in valid_indices[:top_k]]


if __name__ == "__main__":

    query = input("Enter your question: ")

    retrieved_chunks = hybrid_search(query, top_k=10)

    results = rerank(query, retrieved_chunks, top_k=5)

    print("\nRERANKED RESULTS\n")

    for i, result in enumerate(results, start=1):
        print(f"\nResult {i}")
        print("Page:", result["page_number"])
        print("Chunk ID:", result["chunk_id"])
        print("Text:", result["text"][:500])
