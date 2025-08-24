import io, os, uuid
from fastapi import FastAPI, UploadFile, File, HTTPException
from fastapi.responses import JSONResponse, StreamingResponse
from fastapi.middleware.cors import CORSMiddleware
from typing import List
import pandas as pd

from .models import ProcessResponse, RowResult, RetrievalHit
from .excel_io import load_rows, write_results
from .rag import build_index, process_row

app = FastAPI(title="Contract → Excel RAG Filler")

# Configure CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # Allows all origins
    allow_credentials=True,
    allow_methods=["*"],  # Allows all methods
    allow_headers=["*"],  # Allows all headers
)

JOBS = {}

@app.post("/process")
async def process(excel_file: UploadFile = File(...), contract_file: UploadFile = File(...)):
    excel_path = None
    contract_path = None
    
    try:
        # Validate file types
        if not (excel_file.filename and (excel_file.filename.endswith('.xlsx') or excel_file.filename.endswith('.xls'))):
            raise HTTPException(status_code=400, detail="Invalid Excel file format. Please upload a .xlsx or .xls file.")
            
        if not (contract_file.filename and (contract_file.filename.endswith('.pdf') or 
                                          contract_file.filename.endswith('.docx') or 
                                          contract_file.filename.endswith('.doc'))):
            raise HTTPException(status_code=400, detail="Invalid contract file format. Please upload a .pdf, .docx, or .doc file.")
        
        # Save uploads to temp paths
        excel_path = f"/tmp/{uuid.uuid4()}_{excel_file.filename}"
        contract_path = f"/tmp/{uuid.uuid4()}_{contract_file.filename}"
        
        # Read file contents
        excel_content = await excel_file.read()
        contract_content = await contract_file.read()
        
        if not excel_content or not contract_content:
            raise HTTPException(status_code=400, detail="One or more files are empty")
            
        # Save files
        with open(excel_path, "wb") as f:
            f.write(excel_content)
        with open(contract_path, "wb") as f:
            f.write(contract_content)

        # Process files
        try:
            df, tasks = load_rows(excel_path)
            vs = build_index(contract_path)
        except Exception as e:
            raise HTTPException(status_code=400, detail=f"Error processing files: {str(e)}")

        results = []
        for t in tasks:
            try:
                res = process_row(vs, t, k=6)
                results.append(res)
            except Exception as e:
                print(f"Error processing row {t}: {str(e)}")
                continue

        # Write back to Excel
        df = write_results(df, results)
        out_bytes = io.BytesIO()
        with pd.ExcelWriter(out_bytes, engine="openpyxl") as writer:
            df.to_excel(writer, index=False)
        out_bytes.seek(0)

        job_id = str(uuid.uuid4())
        JOBS[job_id] = out_bytes.getvalue()

        # Return minimal response with just the job_id
        return {"job_id": job_id, "status": "success"}
        
    except HTTPException as he:
        raise he
    except Exception as e:
        print(f"Unexpected error: {str(e)}")
        raise HTTPException(status_code=500, detail=f"An error occurred: {str(e)}")
    finally:
        # Clean up temporary files
        if excel_path and os.path.exists(excel_path):
            try:
                os.remove(excel_path)
            except:
                pass
        if contract_path and os.path.exists(contract_path):
            try:
                os.remove(contract_path)
            except:
                pass

@app.get("/download/{job_id}", response_class=StreamingResponse)
async def download(job_id: str):
    if job_id not in JOBS:
        return JSONResponse({"error": "job_id not found"}, status_code=404)
    
    data = JOBS[job_id]
    
    # Clean up the job data after retrieving it
    excel_data = JOBS.pop(job_id, None)
    
    # Create a streaming response with the Excel data
    response = StreamingResponse(
        io.BytesIO(excel_data),
        media_type="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet"
    )
    
    # Set headers to force download
    response.headers["Content-Disposition"] = "attachment; filename=updated_risk_sheet.xlsx"
    response.headers["Content-Type"] = "application/vnd.openxmlformats-officedocument.spreadsheetml.sheet"
    response.headers["Cache-Control"] = "no-cache, no-store, must-revalidate"
    response.headers["Pragma"] = "no-cache"
    response.headers["Expires"] = "0"
    
    return response
