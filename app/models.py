from pydantic import BaseModel
from typing import List, Optional, Dict

class RowTask(BaseModel):
    row_index: int
    area_of_review: str
    description: Optional[str] = None

class RetrievalHit(BaseModel):
    score: float
    page: Optional[int] = None
    text: str

class RowResult(BaseModel):
    row_index: int
    area_of_review: str
    clause_numbers: str
    particulars: str
    suggested_revision: str
    hits: List[RetrievalHit]

class ProcessResponse(BaseModel):
    job_id: str
    results: List[RowResult]
