
from pathlib import Path
import json
import numpy as np
from dotenv import load_dotenv
from google import genai
import os

load_dotenv()

# Gemini API setup
api_key = os.getenv("GEMINI_API_KEY")
if not api_key:
    raise ValueError("GEMINI_API_KEY not found")

client = genai.Client(api_key=api_key)

# File paths
EMBEDDINGS_PATH = Path("documents/parsed/embeddings/embeddings.npy")
METADATA_PATH = Path("documents/parsed/embeddings/metadata.json")

MODEL_NAME = "gemini-embedding-001"


def load_data():
    embeddings = np.load(EMBEDDINGS_PATH)

    with open(METADATA_PATH, "r", encoding="utf-8") as file:
        metadata = json.load(file)

    return embeddings, metadata


def search(query, top_k=5):

    embeddings, metadata = load_data()

    # Generate query embedding
    response = client.models.embed_content(
        model=MODEL_NAME,
        contents=query
    )

    query_embedding = np.array(
        response.embeddings[0].values,
        dtype=np.float32
    )

    # Cosine similarity
    similarities = np.dot(embeddings, query_embedding) / (
        np.linalg.norm(embeddings, axis=1)
        * np.linalg.norm(query_embedding)
    )

    # Get top matching chunks
    top_indices = np.argsort(similarities)[::-1][:top_k]

    results = []

    for index in top_indices:
        results.append({
            "chunk_id": metadata[index]["chunk_id"],
            "page_number": metadata[index]["page_number"],
            "score": float(similarities[index]),
            "text": metadata[index]["text"]
        })

    return results


if __name__ == "__main__":

    question = input("Enter your question: ")

    results = search(question)

    print("\nTOP MATCHING DOCUMENT CHUNKS\n")

    for i, result in enumerate(results, start=1):

        print(f"\nResult {i}")
        print("Page:", result["page_number"])
        print("Score:", round(result["score"], 4))
        print("Text:", result["text"])
        print("-" * 60)
