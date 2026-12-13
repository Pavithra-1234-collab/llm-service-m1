
import json

with open(
    "documents/parsed/chunks.json",
    "r",
    encoding="utf-8"
) as file:
    chunks = json.load(file)

print("Total chunks:", len(chunks))

print("\nFIRST 3 CHUNKS")
for chunk in chunks[:3]:
    print("\n----------------------------")
    print("Chunk ID:", chunk["chunk_id"])
    print("Page:", chunk["page_number"])
    print("Chunk number:", chunk["chunk_number"])
    print("Characters:", len(chunk["text"]))
    print("Text preview:", chunk["text"][:250])

print("\nVALIDATION")
print("Missing page numbers:", sum(
    not chunk.get("page_number") for chunk in chunks
))
print("Empty chunks:", sum(
    not chunk.get("text", "").strip() for chunk in chunks
))
