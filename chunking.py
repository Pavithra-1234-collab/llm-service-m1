
from pathlib import Path
import json

# Input and output paths
INPUT_PATH = Path("documents/parsed/parsed_document.json")
OUTPUT_PATH = Path("documents/parsed/chunks.json")

# Chunking configuration
CHUNK_SIZE = 1000
CHUNK_OVERLAP = 150


def split_text(text):
    chunks = []

    # Split text into paragraphs
    paragraphs = text.split("\n")

    current_chunk = ""

    for paragraph in paragraphs:
        paragraph = paragraph.strip()

        if not paragraph:
            continue

        # Add paragraph to current chunk
        if len(current_chunk) + len(paragraph) + 1 <= CHUNK_SIZE:
            current_chunk += paragraph + "\n"

        else:
            if current_chunk:
                chunks.append(current_chunk.strip())

            # Keep overlap from previous chunk
            overlap = current_chunk[-CHUNK_OVERLAP:]

            current_chunk = overlap + "\n" + paragraph + "\n"

            # Split oversized paragraphs
            while len(current_chunk) > CHUNK_SIZE:
                chunks.append(current_chunk[:CHUNK_SIZE].strip())

                current_chunk = current_chunk[
                    CHUNK_SIZE - CHUNK_OVERLAP:
                ]

    if current_chunk.strip():
        chunks.append(current_chunk.strip())

    return chunks


def create_document_chunks():

    if not INPUT_PATH.exists():
        raise FileNotFoundError(
            f"Parsed document not found: {INPUT_PATH}"
        )

    with open(INPUT_PATH, "r", encoding="utf-8") as file:
        document = json.load(file)

    all_chunks = []

    for page in document["pages"]:

        # Include normal extracted text
        page_content = page["text"]

        # Include extracted tables as text
        for table in page["tables"]:
            page_content += "\n\n"

            for row in table["rows"]:
                page_content += " | ".join(
                    str(cell) if cell is not None else ""
                    for cell in row
                ) + "\n"

        if not page_content.strip():
            continue

        page_chunks = split_text(page_content)

        for chunk_number, chunk_text in enumerate(
            page_chunks, start=1
        ):
            all_chunks.append({
                "chunk_id": len(all_chunks) + 1,
                "page_number": page["page_number"],
                "chunk_number": chunk_number,
                "text": chunk_text
            })

    # Save all chunks
    OUTPUT_PATH.write_text(
        json.dumps(
            all_chunks,
            indent=4,
            ensure_ascii=False
        ),
        encoding="utf-8"
    )

    print("\nCHUNKING COMPLETED!")
    print(f"Total pages: {document['total_pages']}")
    print(f"Total chunks: {len(all_chunks)}")
    print(f"Chunk size: {CHUNK_SIZE}")
    print(f"Chunk overlap: {CHUNK_OVERLAP}")
    print(f"Saved to: {OUTPUT_PATH}")


if __name__ == "__main__":
    create_document_chunks()

