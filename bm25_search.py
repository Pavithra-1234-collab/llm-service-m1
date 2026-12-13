
from pathlib import Path
import json
import re
from rank_bm25 import BM25Okapi

CHUNKS_PATH = Path("documents/parsed/chunks.json")


def tokenize(text):
    """Convert text into lowercase word tokens."""
    return re.findall(r"\b\w+\b", text.lower())


def load_chunks():

    if not CHUNKS_PATH.exists():
        raise FileNotFoundError("chunks.json not found")

    with open(CHUNKS_PATH, "r", encoding="utf-8") as file:
        chunks = json.load(file)

    return chunks


# Load document chunks
chunks = load_chunks()

# Tokenize all chunks
tokenized_chunks = [
    tokenize(chunk["text"])
    for chunk in chunks
]

# Build BM25 index
bm25 = BM25Okapi(tokenized_chunks)


def search(query, top_k=5):

    query_tokens = tokenize(query)

    scores = bm25.get_scores(query_tokens)

    # Get top matching chunk indices
    top_indices = scores.argsort()[::-1][:top_k]

    results = []

    for index in top_indices:

        results.append({
            "chunk_id": chunks[index]["chunk_id"],
            "page_number": chunks[index]["page_number"],
            "score": float(scores[index]),
            "text": chunks[index]["text"]
        })

    return results


if __name__ == "__main__":

    question = input("Enter your question: ")

    results = search(question)

    print("\nTOP BM25 SEARCH RESULTS\n")

    for i, result in enumerate(results, start=1):

        print(f"\nResult {i}")
        print("Page:", result["page_number"])
        print("Score:", round(result["score"], 4))
        print("Text:", result["text"])
        print("-" * 60)
