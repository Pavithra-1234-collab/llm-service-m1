
from vector_search import search as vector_search
from bm25_search import search as bm25_search

# RRF constant
K = 60


def hybrid_search(query, top_k=5):

    # Retrieve results from both search methods
    vector_results = vector_search(query, top_k=10)
    bm25_results = bm25_search(query, top_k=10)

    scores = {}
    documents = {}

    # Add vector search rankings
    for rank, result in enumerate(vector_results, start=1):

        chunk_id = result["chunk_id"]

        scores[chunk_id] = scores.get(chunk_id, 0) + (
            1 / (K + rank)
        )

        documents[chunk_id] = result

    # Add BM25 search rankings
    for rank, result in enumerate(bm25_results, start=1):

        chunk_id = result["chunk_id"]

        scores[chunk_id] = scores.get(chunk_id, 0) + (
            1 / (K + rank)
        )

        documents[chunk_id] = result

    # Sort by combined RRF score
    ranked_chunks = sorted(
        scores.items(),
        key=lambda item: item[1],
        reverse=True
    )

    results = []

    for chunk_id, score in ranked_chunks[:top_k]:

        result = documents[chunk_id].copy()
        result["rrf_score"] = score

        results.append(result)

    return results


if __name__ == "__main__":

    question = input("Enter your question: ")

    results = hybrid_search(question)

    print("\nHYBRID SEARCH RESULTS\n")

    for i, result in enumerate(results, start=1):

        print(f"\nResult {i}")
        print("Chunk ID:", result["chunk_id"])
        print("Page:", result["page_number"])
        print("RRF Score:", round(result["rrf_score"], 5))
        print("Text:", result["text"])
        print("-" * 60)
