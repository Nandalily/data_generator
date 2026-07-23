"""
Step 3: Quick CLI to test retrieval quality before wiring in an LLM.

Usage:
    python query.py "my maize leaves are turning yellow"
    python query.py "my maize leaves are turning yellow" --k 5 --category Crop
"""

import argparse
import chromadb
from sentence_transformers import SentenceTransformer

DB_DIR = "./chroma_db"
COLLECTION_NAME = "fama_knowledge_base"
EMBEDDING_MODEL = "all-MiniLM-L6-v2"


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("question")
    ap.add_argument("--k", type=int, default=5)
    ap.add_argument("--category", default=None, help="optional metadata filter, e.g. Crop / Pest Knowledge")
    args = ap.parse_args()

    model = SentenceTransformer(EMBEDDING_MODEL)
    client = chromadb.PersistentClient(path=DB_DIR)
    collection = client.get_collection(COLLECTION_NAME)

    query_embedding = model.encode([args.question]).tolist()

    where = {"category": args.category} if args.category else None
    results = collection.query(
        query_embeddings=query_embedding,
        n_results=args.k,
        where=where,
    )

    print(f"\nTop {args.k} results for: \"{args.question}\"\n" + "-" * 60)
    for rank, (doc_id, doc, meta, dist) in enumerate(zip(
        results["ids"][0], results["documents"][0],
        results["metadatas"][0], results["distances"][0]
    ), start=1):
        print(f"\n[{rank}] id={doc_id}  distance={dist:.4f}")
        print(f"    source: {meta.get('source_sheet')}")
        print(f"    {doc[:300]}{'...' if len(doc) > 300 else ''}")


if __name__ == "__main__":
    main()
