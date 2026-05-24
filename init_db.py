import os
from sqlalchemy import create_engine, Column, Integer, String, DateTime, Text, Float
from sqlalchemy.orm import declarative_base, sessionmaker
from datetime import datetime

Base = declarative_base()

class Job(Base):
    __tablename__ = 'jobs'
    
    job_id = Column(Integer, primary_key=True, autoincrement=True)
    batch_id = Column(String, index=True)
    file_path = Column(String, nullable=False)
    status = Column(String, default="PENDING", index=True) # PENDING, OCR_DONE, COMPLETED, FAILED
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

class Result(Base):
    __tablename__ = 'results'
    
    job_id = Column(Integer, primary_key=True)
    raw_ocr_text = Column(Text)
    extracted_json_data = Column(Text)
    cer_score = Column(Float, nullable=True)

def init_db(db_path="sqlite:///pipeline.db"):
    engine = create_engine(db_path, echo=True)
    Base.metadata.create_all(engine)
    print(f"Database initialized at {db_path}")
    return engine

if __name__ == "__main__":
    init_db()
