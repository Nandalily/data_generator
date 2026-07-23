"""
FAMA Knowledge Base -> RAG chunks (ETL step)
=============================================
Reads FAMA_Knowledge_Base_Templates_deduped.xlsx and converts it into a
single JSONL file of retrieval-ready chunks: one JSON object per line,
each with `id`, `text` (what gets embedded) and `metadata` (what gets
filtered on).

Usage:
    python etl.py --input FAMA_Knowledge_Base_Templates_deduped.xlsx --output chunks.jsonl
"""

import argparse
import json
import re
import openpyxl

# Sheets 1,2,3,4,16 are row-aligned (same knowledge item across sheets).
ALIGNED_SHEETS = [
    "1-Master Knowledge Doc",
    "2-Problem Identification",
    "3-Diagnosis",
    "4-Recommendation",
    "16-Metadata",
]

# Sheets 5-14 are standalone lookup tables (one row = one independent fact).
STANDALONE_SHEETS = [
    "5-Pest Knowledge",
    "6-Disease Knowledge",
    "7-Livestock Knowledge",
    "8-Veterinary Disease",
    "9-Poultry Knowledge",
    "10-Fisheries",
    "11-Soil Knowledge",
    "12-Fertilizer Knowledge",
    "13-Agrochemical Knowledge",
    "14-Farm Practice",
]

FARMER_LANGUAGE_SHEET = "15-Farmer Language (Important)"


def is_placeholder(value):
    """True for blank cells or the 'e.g. ...' example-row filler."""
    if value is None:
        return True
    s = str(value).strip()
    if s == "":
        return True
    if s.lower().startswith("e.g.") or s.lower().startswith("e.g "):
        return True
    if s.startswith("INSTRUCTIONS"):
        return True
    return False


def sheet_rows(ws):
    """Yield (row_idx, {header: value}) for real data rows only."""
    headers = [c.value for c in ws[2]]  # row 2 = real header row
    for row in ws.iter_rows(min_row=3, values_only=False):
        values = [c.value for c in row]
        # skip the shaded example row and fully blank rows
        if all(is_placeholder(v) for v in values):
            continue
        record = {}
        for h, v in zip(headers, values):
            if h is None:
                continue
            if is_placeholder(v):
                continue
            record[str(h).strip()] = str(v).strip()
        if record:
            yield record


def build_master_chunks(wb):
    """Merge sheets 1-4 + 16 by row position into one chunk per Knowledge ID."""
    sheets = {name: list(sheet_rows(wb[name])) for name in ALIGNED_SHEETS}
    n = max(len(v) for v in sheets.values())
    chunks = []
    for i in range(n):
        master = sheets["1-Master Knowledge Doc"][i] if i < len(sheets["1-Master Knowledge Doc"]) else {}
        problem = sheets["2-Problem Identification"][i] if i < len(sheets["2-Problem Identification"]) else {}
        diagnosis = sheets["3-Diagnosis"][i] if i < len(sheets["3-Diagnosis"]) else {}
        recommendation = sheets["4-Recommendation"][i] if i < len(sheets["4-Recommendation"]) else {}
        metadata = sheets["16-Metadata"][i] if i < len(sheets["16-Metadata"]) else {}

        if not master and not problem:
            continue

        kb_id = master.get("Knowledge ID", f"KB-AUTO-{i:04d}")
        title = master.get("Title", problem.get("Problem Name", "Untitled"))

        parts = []
        if title:
            parts.append(f"{title} ({master.get('Category','')} - {master.get('Subcategory','')}).")
        if master.get("Summary"):
            parts.append(master["Summary"])
        if problem.get("Common User Descriptions"):
            parts.append(f"Farmers describe it as: {problem['Common User Descriptions']}")
        if problem.get("Observable Symptoms"):
            parts.append(f"Observable symptoms: {problem['Observable Symptoms']}")
        if problem.get("Severity Level"):
            parts.append(f"Severity: {problem['Severity Level']}.")
        causes = [diagnosis.get(f"Possible Cause {n}") for n in (1, 2, 3)]
        causes = [c for c in causes if c]
        if causes:
            parts.append("Possible causes: " + "; ".join(causes) + ".")
        if diagnosis.get("Diagnostic Questions"):
            parts.append(f"Diagnostic questions: {diagnosis['Diagnostic Questions']}")
        if recommendation.get("Primary Recommendation"):
            parts.append(f"Recommendation: {recommendation['Primary Recommendation']}")
        if recommendation.get("Immediate Action"):
            parts.append(f"Immediate action: {recommendation['Immediate Action']}")
        if recommendation.get("Prevention"):
            parts.append(f"Prevention: {recommendation['Prevention']}")

        text = " ".join(parts).strip()
        if not text:
            continue

        chunks.append({
            "id": kb_id,
            "text": text,
            "metadata": {
                "source_sheet": "Master Knowledge (merged)",
                "category": master.get("Category", ""),
                "subcategory": master.get("Subcategory", ""),
                "enterprise": master.get("Applicable Enterprise", ""),
                "region": master.get("Applicable Region", metadata.get("Country", "")),
                "season": master.get("Suitable Season", ""),
                "keywords": metadata.get("Keywords", ""),
            }
        })
    return chunks


def build_standalone_chunks(wb):
    """One chunk per row for the domain lookup sheets."""
    chunks = []
    for sheet_name in STANDALONE_SHEETS:
        ws = wb[sheet_name]
        for idx, record in enumerate(sheet_rows(ws)):
            if not record:
                continue
            name_field = next(iter(record.values()))
            title = record.get(list(record.keys())[0], "Untitled")
            text = f"[{sheet_name.split('-',1)[1]}] " + " ".join(
                f"{k}: {v}." for k, v in record.items()
            )
            chunks.append({
                "id": f"{sheet_name.split('-')[0]}-{idx:04d}",
                "text": text,
                "metadata": {
                    "source_sheet": sheet_name.split("-", 1)[1],
                    "title": title,
                }
            })
    return chunks


def build_farmer_language_chunks(wb):
    """Farmer phrasing -> technical term mapping (used for query rewriting, and
    also indexed as its own small chunks so literal farmer phrases are retrievable)."""
    ws = wb[FARMER_LANGUAGE_SHEET]
    chunks = []
    mapping = []
    for idx, record in enumerate(sheet_rows(ws)):
        if not record:
            continue
        statement = record.get("Farmer Statement", "")
        meaning = record.get("Meaning", "")
        term = record.get("Standard Technical Term", "")
        related = record.get("Related Knowledge IDs", "")
        if not statement:
            continue
        mapping.append({"farmer_statement": statement, "meaning": meaning,
                         "technical_term": term, "related_ids": related})
        chunks.append({
            "id": f"LANG-{idx:04d}",
            "text": f"Farmer says: \"{statement}\". Meaning: {meaning}. Technical term: {term}.",
            "metadata": {"source_sheet": "Farmer Language", "technical_term": term,
                         "related_ids": related}
        })
    return chunks, mapping


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--input", required=True)
    ap.add_argument("--output", default="chunks.jsonl")
    ap.add_argument("--lang-map-output", default="farmer_language_map.json")
    args = ap.parse_args()

    wb = openpyxl.load_workbook(args.input, data_only=True)

    all_chunks = []
    all_chunks += build_master_chunks(wb)
    all_chunks += build_standalone_chunks(wb)
    lang_chunks, lang_mapping = build_farmer_language_chunks(wb)
    all_chunks += lang_chunks

    with open(args.output, "w", encoding="utf-8") as f:
        for c in all_chunks:
            f.write(json.dumps(c, ensure_ascii=False) + "\n")

    with open(args.lang_map_output, "w", encoding="utf-8") as f:
        json.dump(lang_mapping, f, ensure_ascii=False, indent=2)

    print(f"Wrote {len(all_chunks)} chunks to {args.output}")
    print(f"Wrote {len(lang_mapping)} farmer-language mappings to {args.lang_map_output}")


if __name__ == "__main__":
    main()
