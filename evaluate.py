import os
import json
from jiwer import cer
from ocr_engine import extract_text
from llm_extractor import extract_structured_data

def evaluate_pipeline():
    total_cer = 0
    exact_matches = 0
    num_files = 5
    
    print("--- Starting Pipeline Evaluation ---")
    
    for i in range(1, num_files + 1):
        img_path = f"test_data/marksheet_{i}.png"
        target_path = f"test_data/target_{i}.json"
        
        if not os.path.exists(img_path) or not os.path.exists(target_path):
            print(f"Missing test data for {img_path}")
            continue
            
        with open(target_path, 'r') as f:
            target_data = json.load(f)
            
        txt_target_path = f"test_data/target_{i}.txt"
        with open(txt_target_path, 'r') as f:
            gt_text = f.read()
            
        print(f"\nProcessing {img_path}...")
        
        # 1. OCR Extraction
        raw_text = extract_text(img_path)
        
        # Clean up both texts for comparison
        clean_raw = raw_text.replace("\n", " ")
        clean_gt = gt_text.replace("\n", " ")
        
        current_cer = cer(clean_gt.lower(), clean_raw.lower())
        total_cer += current_cer
        
        print(f"CER (Character Error Rate): {current_cer:.2f}")
        
        # 2. LLM Extraction
        extracted_json_str = extract_structured_data(raw_text)
        try:
            extracted_data = json.loads(extracted_json_str)
            
            # 3. JSON Schema Match Rate
            # Check if all keys and values match exactly
            is_match = (target_data == extracted_data)
            if is_match:
                print("JSON Match: ✅ EXACT MATCH")
                exact_matches += 1
            else:
                print("JSON Match: ❌ MISMATCH")
                print("Expected:", target_data)
                print("Got     :", extracted_data)
                
        except json.JSONDecodeError:
            print("JSON Match: ❌ INVALID JSON RETURNED")
            
    print("\n--- Final Evaluation Report ---")
    print(f"Average CER: {total_cer / num_files:.2f}")
    print(f"Exact JSON Match Rate: {(exact_matches / num_files) * 100:.1f}%")

if __name__ == "__main__":
    evaluate_pipeline()
