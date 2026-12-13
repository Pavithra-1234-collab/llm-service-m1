
import json
import numpy as np
from pathlib import Path

base = Path("documents/parsed")

embeddings = np.load(base / "embeddings" / "embeddings.npy")

with open(base / "embeddings" / "metadata.json", "r", encoding="utf-8") as f:
    metadata = json.load(f)

with open(base / "chunks.json", "r", encoding="utf-8") as f:
    chunks = json.load(f)

print("EMBEDDING VALIDATION")
print("--------------------")
print("Embedding shape:", embeddings.shape)
print("Metadata records:", len(metadata))
print("Original chunks:", len(chunks))
print("Data type:", embeddings.dtype)
print("Contains NaN:", np.isnan(embeddings).any())
print("Contains infinity:", np.isinf(embeddings).any())

print("\nCOUNT MATCH:", 
      len(embeddings) == len(metadata) == len(chunks))

print("DIMENSIONS MATCH:", embeddings.shape[1] == 3072)

print("\nFIRST METADATA RECORD:")
print(json.dumps(metadata[0], indent=2, ensure_ascii=False))
