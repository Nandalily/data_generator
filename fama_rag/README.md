# FAMA RAG Pipeline — Codespaces Setup

This is a working RAG (Retrieval-Augmented Generation) pipeline built from
`FAMA_Knowledge_Base_Templates_deduped.xlsx`. There's no "model training" step —
RAG works by: **chunk your data → embed it → store in a vector index → retrieve
relevant chunks at query time → hand them to an LLM to write the answer.**

## 0. Open in Codespaces
Put this `fama_rag/` folder in its own repo (or a subfolder of Fama's repo),
push it, and open a Codespace on it as usual.

## 1. Install dependencies
```bash
cd fama_rag
pip install -r requirements.txt --break-system-packages
```
(First run will download the `all-MiniLM-L6-v2` embedding model from
Hugging Face — a few hundred MB, one-time, needs internet.)

## 2. Convert the spreadsheet into chunks
```bash
python etl.py --input FAMA_Knowledge_Base_Templates_deduped.xlsx --output chunks.jsonl
```
This produces `chunks.jsonl` (one JSON object per line — the unit that gets
embedded and retrieved) and `farmer_language_map.json` (a lookup table from
farmer phrasing to standard technical terms, useful for query rewriting).

Already run once for you — the file gave **8,437 chunks**:
| source | chunks |
|---|---|
| Master Knowledge (merged 1+2+3+4+16) | 1,499 |
| Soil Knowledge | 1,499 |
| Farmer Language | 1,499 |
| Poultry Knowledge | 840 |
| Fertilizer Knowledge | 840 |
| Pest Knowledge | 800 |
| Farm Practice | 780 |
| Disease Knowledge | 320 |
| Veterinary Disease | 200 |
| Livestock Knowledge | 80 |
| Fisheries | 60 |
| Agrochemical Knowledge | 20 |

⚠️ Agrochemical Knowledge only has 20 real entries — expect weak retrieval
there until more rows are added to the spreadsheet.

## 3. Build the vector index
```bash
python build_index.py
```
This embeds every chunk locally (no API key needed for this step) and
persists a Chroma vector database to `./chroma_db/`. Re-run this any time
`chunks.jsonl` changes.

## 4. Sanity-check retrieval before adding an LLM
```bash
python query.py "my maize leaves are turning yellow"
python query.py "chicken has green diarrhea" --category "Poultry Knowledge"
```
Look at the results — do the top matches actually make sense for the
question? This is the step to tune before wiring anything into Fama.

## 5. Serve it as an API for Laravel to call
```bash
export ANTHROPIC_API_KEY=sk-ant-...   # get one from console.anthropic.com
uvicorn api:app --reload --host 0.0.0.0 --port 8000
```
Codespaces will offer to forward port 8000 — make it public or keep it
private and call it from Laravel's backend over the internal Codespaces URL.

Test it:
```bash
curl -X POST http://localhost:8000/query \
  -H "Content-Type: application/json" \
  -d '{"question": "my maize leaves are turning yellow"}'
```

From Fama (Laravel), call this same endpoint with Guzzle/HTTP facade from a
controller — treat it exactly like any other internal microservice call.

## 6. Where to go next
- **Reranking**: if top-k results are noisy, add a cross-encoder rerank step
  (`sentence-transformers` has `CrossEncoder` models) before sending to the LLM.
- **Query rewriting**: run the farmer's question through `farmer_language_map.json`
  first to translate local phrasing to technical terms before embedding.
- **Evaluation set**: write 30-50 real farmer-style questions with the
  Knowledge ID you'd expect back, and check retrieval hit-rate whenever you
  change the embedding model, chunking, or index.
- **Bigger embedding model**: if `all-MiniLM-L6-v2` isn't precise enough,
  try `bge-base-en-v1.5` (slower, better quality) — one-line swap in
  `build_index.py` and `query.py`.
- **Filling data gaps**: Agrochemical Knowledge and Fisheries are thin —
  the RAG system is only as good as what's in the sheet.
