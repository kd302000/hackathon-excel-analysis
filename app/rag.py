from typing import List, Dict, Any
from .parsers import read_docx, read_pdf
from .chunker import chunk_texts
from .vectorstore import InMemoryVectorStore
from .llm import ask_llm

def build_index(contract_path: str):
    if contract_path.lower().endswith(".pdf"):
        pages = read_pdf(contract_path)
    else:
        pages = read_docx(contract_path)
    chunks = chunk_texts(pages)
    vs = InMemoryVectorStore()
    vs.add_texts(chunks)
    return vs

def process_row(vs: InMemoryVectorStore, row_task: Dict[str, Any], k: int = 6) -> Dict[str, Any]:
    area = row_task["area_of_review"]
    description = row_task.get("description", "") or ""
    query = f"{area}. {description}".strip(". ")  # compact
    hits = vs.search(query, k=k)
    llm_out = ask_llm(area, description, hits)
    return {
        "row_index": row_task["row_index"],
        "area_of_review": area,
        "clause_numbers": llm_out.get("clause_numbers", "NA"),
        "particulars": llm_out.get("particulars", "NA"),
        "suggested_revision": llm_out.get("suggested_revision", "NA"),
        "hits": hits,
    }
