
from pathlib import Path
import json
import os
import time
import numpy as np
from dotenv import load_dotenv
from google import genai

load_dotenv()

api_key = os.getenv("GEMINI_API_KEY")
if not api_key:
    raise ValueError("GEMINI_API_KEY not found in .env")

client = genai.Client(api_key=api_key)

CHUNKS_PATH = Path("documents/parsed/chunks.json")
OUTPUT_DIR = Path("documents/parsed/embeddings")

EMBEDDINGS_PATH = OUTPUT_DIR / "embeddings.npy"
METADATA_PATH = OUTPUT_DIR / "metadata.json"

MODEL_NAME = "gemini-embedding-001"
BATCH_SIZE = 10
WAIT_SECONDS = 60


def generate_embeddings():

    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

    with open(CHUNKS_PATH, "r", encoding="utf-8") as file:
        chunks = json.load(file)

    # Resume previously saved progress
    if EMBEDDINGS_PATH.exists() and METADATA_PATH.exists():
        embeddings = np.load(EMBEDDINGS_PATH).tolist()

        with open(METADATA_PATH, "r", encoding="utf-8") as file:
            metadata = json.load(file)

        start_index = len(embeddings)

        print(f"Resuming from chunk {start_index + 1}")

    else:
        embeddings = []
        metadata = []
        start_index = 0

    total_chunks = len(chunks)

    for start in range(start_index, total_chunks, BATCH_SIZE):

        batch = chunks[start:start + BATCH_SIZE]
        texts = [chunk["text"] for chunk in batch]

        print(f"\nProcessing chunks {start + 1} to {start + len(batch)}")

        try:
            response = client.models.embed_content(
                model=MODEL_NAME,
                contents=texts
            )

            batch_embeddings = [
                item.values for item in response.embeddings
            ]

            embeddings.extend(batch_embeddings)

            for chunk in batch:
                metadata.append({
                    "chunk_id": chunk["chunk_id"],
                    "page_number": chunk["page_number"],
                    "chunk_number": chunk["chunk_number"],
                    "text": chunk["text"]
                })

            # Save after every successful batch
            np.save(
                EMBEDDINGS_PATH,
                np.array(embeddings, dtype=np.float32)
            )

            with open(METADATA_PATH, "w", encoding="utf-8") as file:
                json.dump(metadata, file, indent=4, ensure_ascii=False)

            print(f"Saved progress: {len(embeddings)}/{total_chunks}")

        except Exception as error:
            print("\nEmbedding request failed:", error)
            print("Your previous progress has been saved.")
            print("Run the script again later to resume.")
            return

        if start + BATCH_SIZE < total_chunks:
            print(f"Waiting {WAIT_SECONDS} seconds...")
            time.sleep(WAIT_SECONDS)

    print("\nALL EMBEDDINGS GENERATED SUCCESSFULLY!")
    print("Total embeddings:", len(embeddings))
    print("Dimensions:", len(embeddings[0]))
    print("Shape:", np.array(embeddings).shape)


if __name__ == "__main__":
    generate_embeddings()
