from typing import List, Dict, Tuple
import tiktoken

def chunk_texts(pages: List[Tuple[str, int]], model_name: str = "gpt-4o-mini", max_tokens: int = 800, overlap: int = 150):
    # pages: [(text, page_no)]
    enc = tiktoken.get_encoding("cl100k_base")
    chunks = []
    for text, page in pages:
        tokens = enc.encode(text)
        start = 0
        while start < len(tokens):
            end = min(start + max_tokens, len(tokens))
            token_slice = tokens[start:end]
            chunk_text = enc.decode(token_slice)
            chunks.append({"page": page, "text": chunk_text})
            if end == len(tokens):
                break
            start = end - overlap
            if start < 0:
                start = 0
    return chunks
