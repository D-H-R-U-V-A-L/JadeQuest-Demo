import json
import re
from pydantic import BaseModel, Field
from typing import List
import ollama

class SubjectResult(BaseModel):
    subject: str
    credit_points: int
    grade_points: int

class MarksheetSchema(BaseModel):
    name: str = Field(description="The full name of the student")
    enrollment_number: str = Field(description="The unique enrollment number")
    subjects: List[SubjectResult] = Field(description="List of subjects and their grades")

def mock_extract(raw_text: str) -> str:
    """
    Fallback regex-based extraction if Ollama is not installed or running.
    This allows the pipeline demo to run completely end-to-end on any machine.
    """
    name_match = re.search(r"Name:\s*(.+)", raw_text)
    enr_match = re.search(r"Enrollment Number:\s*(.+)", raw_text)
    
    name = name_match.group(1).strip() if name_match else "Unknown"
    enr = enr_match.group(1).strip() if enr_match else "Unknown"
    
    # Very basic heuristic for mock subjects
    subjects = []
    lines = raw_text.split("\n")
    for line in lines:
        parts = line.split()
        if len(parts) >= 2 and any(p.isdigit() for p in parts):
            digits = [int(p) for p in parts if p.isdigit()]
            words = [p for p in parts if not p.isdigit()]
            
            if words and len(digits) >= 2:
                sub_name = " ".join(words)
                # Filter out headers
                if "Subject" not in sub_name and "Credit" not in sub_name and "Date" not in sub_name and "Grade" not in sub_name:
                    subjects.append({
                        "subject": sub_name,
                        "credit_points": digits[-2],
                        "grade_points": digits[-1]
                    })
            
    data = {
        "name": name,
        "enrollment_number": enr,
        "subjects": subjects
    }
    return json.dumps(data)

def extract_structured_data(raw_ocr_text: str, model_name: str = "qwen2.5:3b") -> str:
    """
    Sends the raw OCR text to a local LLM via Ollama to extract structured JSON.
    Guarantees deterministic output by using temperature=0 and JSON formatting.
    Falls back to mock_extract if Ollama is unavailable.
    """
    schema_dict = MarksheetSchema.model_json_schema()
    
    prompt = f"""
    Extract the student's name, enrollment number, and the list of subjects with their credit points and grade points from the OCR text.
    
    Raw OCR Text:
    {raw_ocr_text}
    """
    
    try:
        response = ollama.chat(
            model=model_name,
            messages=[
                {"role": "user", "content": prompt}
            ],
            format=schema_dict, # Enforces strict JSON output matching Pydantic schema
            options={
                "temperature": 0.0, # Deterministic output
                "seed": 42
            }
        )
        return response['message']['content']
    except Exception as e:
        print(f"⚠️ Local LLM connection failed: {e}. Falling back to Regex parser for demo.")
        return mock_extract(raw_ocr_text)

if __name__ == "__main__":
    sample_text = "Name: John Doe\nEnrollment Number: ENR-1234-ABCD\nSubject Credit Points Grade Points\nPhysics 4 9\nMaths 4 8"
    print("Testing extraction...")
    result_json = extract_structured_data(sample_text)
    print(result_json)
