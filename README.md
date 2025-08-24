# Contract → Excel RAG Filler (FastAPI)

This app takes:
- **Excel** (your Risk Assessment sheet)
- **Contract** (DOCX or PDF)

It iterates **all rows** in the **Area of Review** column, searches the contract for relevant passages, asks an LLM to analyze, and writes results back to Excel:

- `Clause No.s`
- `Particulars of the Clause`
- `Suggested Revision`

## Quickstart

```bash
python -m venv .venv && source .venv/bin/activate  # on Windows: .venv\Scripts\activate
pip install -r requirements.txt
export OPENAI_API_KEY=YOUR_KEY   # set your key (Power users can swap in another provider inside app/llm.py)
uvicorn app.main:app --reload --port 8000
```

Open the swagger UI: http://localhost:8000/docs

### Endpoint

`POST /process` (multipart form-data)
- `excel_file`: the risk sheet (.xlsx)
- `contract_file`: the contract (.docx or .pdf)

Returns a JSON report and the updated Excel as a file download at `GET /download/{job_id}`.

## Notes

- Vector store: in-memory cosine similarity using SentenceTransformers `all-MiniLM-L6-v2`.
- Chunking: ~800 tokens with 150-token overlap (heuristic). Page numbers preserved for traceability when reading PDFs.
- If `OPENAI_API_KEY` is not set, the app will produce placeholder values (`"NA"`) but still writes Excel.
- Change target columns in `app/excel_io.py` if your sheet uses different headers (case-insensitive match).
