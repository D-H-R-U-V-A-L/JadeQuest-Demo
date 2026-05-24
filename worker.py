import time
import multiprocessing
from sqlalchemy.orm import sessionmaker
from init_db import init_db, Job, Result
from ocr_engine import extract_text
from llm_extractor import extract_structured_data

def cpu_worker_process(db_path="sqlite:///pipeline.db"):
    """
    Worker Pool A (CPU): Polls for PENDING jobs and runs OCR.
    """
    engine = init_db(db_path)
    Session = sessionmaker(bind=engine)
    
    print("[CPU Worker] Started and polling for PENDING jobs...")
    while True:
        with Session() as session:
            # Simple polling with basic locking mechanism using status
            # For PostgreSQL, we'd use SELECT FOR UPDATE SKIP LOCKED
            job = session.query(Job).filter(Job.status == "PENDING").first()
            if job:
                # Mark as processing to prevent other workers from picking it up
                job.status = "PROCESSING_OCR"
                session.commit()
                
                try:
                    print(f"[CPU Worker] Processing Job {job.job_id} for file {job.file_path}")
                    raw_text = extract_text(job.file_path)
                    
                    # Create or update Result
                    result = session.query(Result).filter(Result.job_id == job.job_id).first()
                    if not result:
                        result = Result(job_id=job.job_id, raw_ocr_text=raw_text)
                        session.add(result)
                    else:
                        result.raw_ocr_text = raw_text
                    
                    job.status = "OCR_DONE"
                    session.commit()
                    print(f"[CPU Worker] Completed Job {job.job_id}")
                except Exception as e:
                    print(f"[CPU Worker] Error on Job {job.job_id}: {e}")
                    job.status = "FAILED"
                    session.commit()
            else:
                # No jobs, sleep
                time.sleep(2)

def gpu_worker_process(db_path="sqlite:///pipeline.db"):
    """
    Worker Pool B (GPU/LLM): Polls for OCR_DONE jobs and runs LLM Extraction.
    """
    engine = init_db(db_path)
    Session = sessionmaker(bind=engine)
    
    print("[GPU Worker] Started and polling for OCR_DONE jobs...")
    while True:
        with Session() as session:
            job = session.query(Job).filter(Job.status == "OCR_DONE").first()
            if job:
                job.status = "PROCESSING_LLM"
                session.commit()
                
                try:
                    print(f"[GPU Worker] Processing Job {job.job_id} for file {job.file_path}")
                    result = session.query(Result).filter(Result.job_id == job.job_id).first()
                    
                    if result and result.raw_ocr_text:
                        structured_data = extract_structured_data(result.raw_ocr_text)
                        result.extracted_json_data = structured_data
                        
                        job.status = "COMPLETED"
                        session.commit()
                        print(f"[GPU Worker] Completed Job {job.job_id}")
                    else:
                        raise ValueError("No OCR text found for extraction")
                except Exception as e:
                    print(f"[GPU Worker] Error on Job {job.job_id}: {e}")
                    job.status = "FAILED"
                    session.commit()
            else:
                time.sleep(2)

def start_workers():
    cpu_proc = multiprocessing.Process(target=cpu_worker_process)
    gpu_proc = multiprocessing.Process(target=gpu_worker_process)
    
    cpu_proc.start()
    gpu_proc.start()
    
    return cpu_proc, gpu_proc

if __name__ == "__main__":
    cpu_proc, gpu_proc = start_workers()
    try:
        cpu_proc.join()
        gpu_proc.join()
    except KeyboardInterrupt:
        cpu_proc.terminate()
        gpu_proc.terminate()
