
from pathlib import Path
import json
import os

import numpy as np
from dotenv import load_dotenv
from google import genai
from google.genai import types

load_dotenv()

client = genai.Client(
    api_key=os.getenv("GEMINI_API_KEY")
)

BASE_DIR = Path("documents/parsed/embeddings")

EMBEDDINGS_PATH = BASE_DIR / "embeddings.npy"
METADATA_PATH = BASE_DIR / "metadata.json"

MODEL_NAME = "gemini-embedding-001"


# Load saved embeddings and metadata
embeddings = np.load(EMBEDDINGS_PATH)

with open(METADATA_PATH, "r", encoding="utf-8") as f:
    metadata = json.load(f)


def retrieve_chunks(query, top_k=5):

    # Convert user query into an embedding
    response = client.models.embed_content(
        model=MODEL_NAME,
        contents=query,
        config=types.EmbedContentConfig(
            task_type="RETRIEVAL_QUERY"
        )
    )

    query_vector = np.array(
        response.embeddings[0].values,
        dtype=np.float32
    )

    # Calculate cosine similarity
    query_norm = np.linalg.norm(query_vector)
    embedding_norms = np.linalg.norm(
        embeddings, axis=1
    )

    similarities = (
        embeddings @ query_vector
    ) / (embedding_norms * query_norm + 1e-10)

    # Get top matching chunks
    top_indices = np.argsort(similarities)[::-1][:top_k]

    results = []

    for index in top_indices:
        results.append({
            "chunk_id": metadata[index]["chunk_id"],
            "page_number": metadata[index]["page_number"],
            "text": metadata[index]["text"],
            "similarity": float(similarities[index])
        })

    return results


if __name__ == "__main__":

    question = input("\nEnter your question: ")

    results = retrieve_chunks(question)

    print("\nTOP MATCHING CHUNKS")
    print("=" * 60)

    for rank, result in enumerate(results, start=1):

        print(f"\nRank: {rank}")
        print("Chunk ID:", result["chunk_id"])
        print("Page:", result["page_number"])
        print("Similarity:", round(result["similarity"], 4))
        print("Text:", result["text"][:1000])
        print("-" * 60)
