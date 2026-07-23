"""
Step 2: Embed chunks.jsonl and build a persistent local vector index (Chroma).

Run this ONCE (and again whenever chunks.jsonl changes) inside your Codespace:

    python build_index.py

It creates a ./chroma_db folder on disk. Nothing here needs an API key -
embeddings run locally via sentence-transformers, so this works fully offline
after the first model download.
"""

import json
import chromadb
from sentence_transformers import SentenceTransformer

CHUNKS_FILE = "chunks.jsonl"
DB_DIR = "./chroma_db"
COLLECTION_NAME = "fama_knowledge_base"
EMBEDDING_MODEL = "all-MiniLM-L6-v2"  # small, fast, good enough to start; upgrade later if needed
BATCH_SIZE = 128


def load_chunks(path):
    chunks = []
    with open(path, encoding="utf-8") as f:
        for line in f:
            line = line.strip()
            if line:
                chunks.append(json.loads(line))
    return chunks


def main():
    chunks = load_chunks(CHUNKS_FILE)
    print(f"Loaded {len(chunks)} chunks")

    print(f"Loading embedding model: {EMBEDDING_MODEL} ...")
    model = SentenceTransformer(EMBEDDING_MODEL)

    client = chromadb.PersistentClient(path=DB_DIR)
    # Fresh build each time this script runs, so re-running is always safe
    try:
        client.delete_collection(COLLECTION_NAME)
    except Exception:
        pass
    collection = client.create_collection(COLLECTION_NAME)

    for i in range(0, len(chunks), BATCH_SIZE):
        batch = chunks[i:i + BATCH_SIZE]
        texts = [c["text"] for c in batch]
        ids = [c["id"] for c in batch]
        # Chroma metadata values must be str/int/float/bool, so stringify everything
        metadatas = [{k: str(v) for k, v in c["metadata"].items()} for c in batch]

        embeddings = model.encode(texts, show_progress_bar=False).tolist()

        collection.add(
            ids=ids,
            embeddings=embeddings,
            documents=texts,
            metadatas=metadatas,
        )
        print(f"  indexed {min(i + BATCH_SIZE, len(chunks))}/{len(chunks)}")

    print(f"Done. Vector index persisted at {DB_DIR}/ with {collection.count()} vectors.")


if __name__ == "__main__":
    main()
