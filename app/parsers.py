from typing import List, Tuple
import pdfplumber
from docx import Document

def read_docx(path: str) -> List[Tuple[str, int]]:
    # returns list of (text, page_num_like) but docx has no pages, so None
    doc = Document(path)
    texts = []
    buff = []
    for p in doc.paragraphs:
        t = p.text.strip()
        if t:
            buff.append(t)
    full = "\n".join(buff)
    # Splitting into faux-pages of ~1500 characters for traceability
    faux_pages = []
    chunk = []
    size = 0
    page_size = 1500
    page_no = 1
    for line in full.split("\n"):
        if size + len(line) > page_size:
            faux_pages.append(("\n".join(chunk), page_no))
            page_no += 1
            chunk = [line]
            size = len(line)
        else:
            chunk.append(line)
            size += len(line)
    if chunk:
        faux_pages.append(("\n".join(chunk), page_no))
    return faux_pages

def read_pdf(path: str) -> List[Tuple[str, int]]:
    # returns list of (text, page_number)
    pages = []
    with pdfplumber.open(path) as pdf:
        for i, page in enumerate(pdf.pages, start=1):
            text = (page.extract_text() or "").strip()
            if text:
                pages.append((text, i))
    return pages
