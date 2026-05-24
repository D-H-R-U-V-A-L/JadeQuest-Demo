import cv2
import easyocr
import numpy as np
import warnings

# Suppress easyocr warnings about CPU/GPU
warnings.filterwarnings("ignore", category=UserWarning)

# Initialize EasyOCR reader once to save time across multiple calls
# We use English ('en')
reader = easyocr.Reader(['en'], gpu=True) # Will automatically fallback to CPU if no compatible GPU

def preprocess_image(image_path):
    """
    Apply OpenCV preprocessing to enhance image for OCR.
    """
    img = cv2.imread(image_path)
    if img is None:
        raise ValueError(f"Could not read image: {image_path}")
    
    # Convert to grayscale
    gray = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY)
    
    # Apply a slight blur to reduce noise
    blurred = cv2.GaussianBlur(gray, (3, 3), 0)
    
    # Adaptive thresholding to handle varying illumination (simulated scan artifacts)
    # Using THRESH_BINARY to get black text on white background
    processed_img = cv2.adaptiveThreshold(
        blurred, 255, cv2.ADAPTIVE_THRESH_GAUSSIAN_C, cv2.THRESH_BINARY, 15, 5
    )
    
    return processed_img

def extract_text(image_path):
    """
    Run EasyOCR on the image and return the combined text, grouping by lines.
    """
    # Use native paragraph grouping to handle horizontal spacing
    lines = reader.readtext(image_path, detail=0, paragraph=True)
    return "\n".join(lines)

if __name__ == "__main__":
    import sys
    if len(sys.argv) > 1:
        test_path = sys.argv[1]
    else:
        test_path = "test_data/marksheet_1.png"
    print(f"Extracting text from {test_path}...")
    extracted_text = extract_text(test_path)
    print("\n--- Extracted Text ---")
    print(extracted_text)
