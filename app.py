import os
import zipfile
import shutil
import uuid
from fastapi import FastAPI, File, UploadForm, UploadFile, BackgroundTasks
from fastapi.responses import JSONResponse
from sqlalchemy.orm import sessionmaker
from init_db import init_db, Job, Result
from typing import List

app = FastAPI(title="Local Document Processing Pipeline")

# Initialize DB connection
engine = init_db("sqlite:///pipeline.db")
Session = sessionmaker(bind=engine)

UPLOAD_DIR = "uploads"
os.makedirs(UPLOAD_DIR, exist_ok=True)

@app.post("/upload_zip")
async def upload_zip(file: UploadFile = File(...)):
    """
    Endpoint to upload a ZIP file containing scanned marksheet images.
    Extracts the images and enqueues them for processing.
    """
    if not file.filename.endswith('.zip'):
        return JSONResponse(status_code=400, content={"error": "File must be a ZIP archive."})
        
    batch_id = str(uuid.uuid4())
    batch_dir = os.path.join(UPLOAD_DIR, batch_id)
    os.makedirs(batch_dir, exist_ok=True)
    
    zip_path = os.path.join(batch_dir, file.filename)
    with open(zip_path, "wb") as buffer:
        shutil.copyfileobj(file.file, buffer)
        
    enqueued_jobs = []
    
    # Extract and enqueue
    with zipfile.ZipFile(zip_path, 'r') as zip_ref:
        zip_ref.extractall(batch_dir)
        
        with Session() as session:
            for filename in zip_ref.namelist():
                # Filter for image files
                if filename.lower().endswith(('.png', '.jpg', '.jpeg', '.tiff', '.bmp')):
                    file_path = os.path.join(batch_dir, filename)
                    
                    new_job = Job(batch_id=batch_id, file_path=file_path, status="PENDING")
                    session.add(new_job)
                    session.commit()
                    enqueued_jobs.append(new_job.job_id)

    return {"message": "Files extracted and jobs enqueued.", "batch_id": batch_id, "jobs_enqueued": len(enqueued_jobs)}

@app.post("/upload_image")
async def upload_image(file: UploadFile = File(...)):
    """
    Helper endpoint to upload a single image for testing.
    """
    batch_id = f"single_{uuid.uuid4().hex[:8]}"
    file_path = os.path.join(UPLOAD_DIR, f"{batch_id}_{file.filename}")
    
    with open(file_path, "wb") as buffer:
        shutil.copyfileobj(file.file, buffer)
        
    with Session() as session:
        new_job = Job(batch_id=batch_id, file_path=file_path, status="PENDING")
        session.add(new_job)
        session.commit()
        job_id = new_job.job_id

    return {"message": "Job enqueued.", "job_id": job_id}

@app.get("/status/{job_id}")
def get_job_status(job_id: int):
    """
    Check the status and results of a specific job.
    """
    with Session() as session:
        job = session.query(Job).filter(Job.job_id == job_id).first()
        if not job:
            return JSONResponse(status_code=404, content={"error": "Job not found"})
            
        result = session.query(Result).filter(Result.job_id == job_id).first()
        
        response = {
            "job_id": job.job_id,
            "status": job.status,
            "file_path": job.file_path,
        }
        
        if result:
            response["raw_ocr_text"] = result.raw_ocr_text
            if result.extracted_json_data:
                import json
                try:
                    response["extracted_json"] = json.loads(result.extracted_json_data)
                except:
                    response["extracted_json"] = result.extracted_json_data
                    
        return response

@app.get("/batch/{batch_id}")
def get_batch_status(batch_id: str):
    """
    Check status of all jobs in a batch.
    """
    with Session() as session:
        jobs = session.query(Job).filter(Job.batch_id == batch_id).all()
        return {
            "batch_id": batch_id,
            "total_jobs": len(jobs),
            "jobs": [{"job_id": j.job_id, "status": j.status} for j in jobs]
        }
