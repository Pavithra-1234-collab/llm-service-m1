
import json
import os
import time

from dotenv import load_dotenv
from google import genai
from google.genai import types

from reranker import rerank
from hybrid_search import hybrid_search

load_dotenv()

api_key = os.getenv("GEMINI_API_KEY")

if not api_key:
    raise ValueError("GEMINI_API_KEY not found in .env file")

client = genai.Client(api_key=api_key)


def check_relevance(query, chunks):

    if not chunks:
        return {
            "status": "success",
            "relevant": False,
            "reason": "No documents were retrieved."
        }

    context = "\n\n".join(
        f"Page {chunk['page_number']}: {chunk['text'][:1000]}"
        for chunk in chunks
    )

    prompt = f"""
You are a relevance evaluator for a fisheries research document.

USER QUESTION:
{query}

RETRIEVED DOCUMENT CONTENT:
{context}

Determine whether the retrieved content contains enough
relevant information to answer the user's question.

Rules:
1. Return relevant=true only if the content supports answering
   the question.
2. Return relevant=false if the content does not support answering it.
3. Do not mark content relevant merely because it contains
   similar keywords.
4. Do not use outside knowledge.
5. Give a short reason for your decision.
"""

    response = None

    # Retry Gemini request up to 3 times
    for attempt in range(3):

        try:
            print(f"\nChecking relevance... Attempt {attempt + 1}")

            response = client.models.generate_content(
                model="gemini-3.5-flash-lite",
                contents=prompt,
                config=types.GenerateContentConfig(
                    response_mime_type="application/json",
                    response_schema={
                        "type": "OBJECT",
                        "properties": {
                            "relevant": {
                                "type": "BOOLEAN"
                            },
                            "reason": {
                                "type": "STRING"
                            }
                        },
                        "required": ["relevant", "reason"]
                    }
                )
            )

            break

        except Exception as e:

            print(f"Gemini attempt {attempt + 1} failed: {e}")

            if attempt < 2:
                print("Retrying in 10 seconds...")
                time.sleep(10)

    # Handle API failure separately from irrelevance
    if response is None:
        return {
            "status": "error",
            "relevant": None,
            "reason": "Gemini service unavailable after 3 attempts."
        }

    # Handle empty response
    if not response.text or not response.text.strip():
        return {
            "status": "error",
            "relevant": None,
            "reason": "Gemini returned an empty response."
        }

    # Parse structured JSON response
    try:
        result = json.loads(response.text)

        if not isinstance(result.get("relevant"), bool):
            raise ValueError("Invalid relevance value")

        return {
            "status": "success",
            "relevant": result["relevant"],
            "reason": result.get("reason", "No reason provided.")
        }

    except (json.JSONDecodeError, ValueError) as e:
        return {
            "status": "error",
            "relevant": None,
            "reason": f"Invalid Gemini response: {e}"
        }


if __name__ == "__main__":

    query = input("Enter your question: ")

    # Step 1: Retrieve relevant chunks
    retrieved_chunks = hybrid_search(query, top_k=10)

    # Step 2: Rerank retrieved chunks
    reranked_chunks = rerank(
        query,
        retrieved_chunks,
        top_k=5
    )

    # Step 3: Check relevance
    gate_result = check_relevance(
        query,
        reranked_chunks
    )

    print("\n========== RELEVANCE GATE RESULT ==========")

    print("Status:", gate_result["status"])
    print("Relevant:", gate_result["relevant"])
    print("Reason:", gate_result["reason"])

    if gate_result["status"] == "error":

        print("\nRelevance check failed. Please try again later.")

    elif gate_result["relevant"]:

        print("\nSUCCESS: Documents passed the relevance gate.")

    else:

        print("\nI don't know. The document does not contain enough relevant information.")

    print("\n===========================================")
