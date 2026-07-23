"""
Step 4: Serve the RAG pipeline as an HTTP API that your Laravel (Fama) app calls.

Run in Codespaces:
    export ANTHROPIC_API_KEY=sk-ant-...
    uvicorn api:app --reload --host 0.0.0.0 --port 8000

Then from Laravel, POST to http://<codespace-url>:8000/query
    {
      "question": "my maize leaves are turning yellow",
      "category": null,      # optional filter
      "top_k": 5
    }
"""

import os
import chromadb
from fastapi import FastAPI
from pydantic import BaseModel
from sentence_transformers import SentenceTransformer
from anthropic import Anthropic

DB_DIR = "./chroma_db"
COLLECTION_NAME = "fama_knowledge_base"
EMBEDDING_MODEL = "all-MiniLM-L6-v2"
GENERATION_MODEL = "claude-sonnet-5"  # or "claude-haiku-4-5-20251001" for a cheaper/faster option

app = FastAPI(title="FAMA RAG Service")

# Load once at startup, reuse across requests
embed_model = SentenceTransformer(EMBEDDING_MODEL)
chroma_client = chromadb.PersistentClient(path=DB_DIR)
collection = chroma_client.get_collection(COLLECTION_NAME)
llm_client = Anthropic(api_key=os.environ.get("ANTHROPIC_API_KEY"))


class QueryRequest(BaseModel):
    question: str
    category: str | None = None
    top_k: int = 5


class Source(BaseModel):
    id: str
    source_sheet: str
    snippet: str


class QueryResponse(BaseModel):
    answer: str
    sources: list[Source]


SYSTEM_PROMPT = """You are an agricultural extension assistant for Ugandan farmers (FAMA platform).
Answer ONLY using the knowledge base excerpts provided below. If the excerpts don't cover
the question, say so plainly and suggest contacting a local extension officer -
do not invent dosages, prices, or treatments that aren't in the excerpts.
Keep answers practical and in plain language a farmer would understand.
Always mention the relevant Knowledge ID(s) you drew from at the end of your answer."""


@app.post("/query", response_model=QueryResponse)
def query(req: QueryRequest):
    query_embedding = embed_model.encode([req.question]).tolist()
    where = {"category": req.category} if req.category else None

    results = collection.query(
        query_embeddings=query_embedding,
        n_results=req.top_k,
        where=where,
    )

    docs = results["documents"][0]
    metas = results["metadatas"][0]
    ids = results["ids"][0]

    context_block = "\n\n".join(
        f"[{doc_id}] ({meta.get('source_sheet')}) {doc}"
        for doc_id, doc, meta in zip(ids, docs, metas)
    )

    user_prompt = f"""Knowledge base excerpts:
{context_block}

Farmer's question: {req.question}

Answer the farmer's question using only the excerpts above."""

    response = llm_client.messages.create(
        model=GENERATION_MODEL,
        max_tokens=800,
        system=SYSTEM_PROMPT,
        messages=[{"role": "user", "content": user_prompt}],
    )

    answer_text = "".join(
        block.text for block in response.content if block.type == "text"
    )

    sources = [
        Source(id=doc_id, source_sheet=meta.get("source_sheet", ""), snippet=doc[:200])
        for doc_id, doc, meta in zip(ids, docs, metas)
    ]

    return QueryResponse(answer=answer_text, sources=sources)


@app.get("/health")
def health():
    return {"status": "ok", "vectors": collection.count()}
