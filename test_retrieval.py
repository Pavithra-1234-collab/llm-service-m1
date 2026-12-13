
from retrieval import retrieve_chunks

question = "Which state recorded the highest marine fish landings in 2023?"

results = retrieve_chunks(question, top_k=5)

for i, result in enumerate(results, start=1):
    print(f"\nRANK {i}")
    print("Page:", result["page_number"])
    print("Similarity:", round(result["similarity"], 4))
    print("Text:", result["text"][:600])
    print("-" * 50)
