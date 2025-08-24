export interface RetrievalHit {
  score: number;
  page?: number;
  text: string;
}

export interface RowResult {
  row_index: number;
  area_of_review: string;
  clause_numbers: string;
  particulars: string;
  suggested_revision: string;
  hits: RetrievalHit[];
}

export interface ProcessResponse {
  job_id: string;
  results: RowResult[];
}
