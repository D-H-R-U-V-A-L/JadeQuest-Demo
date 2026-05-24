import os
import json
import random
from PIL import Image, ImageDraw, ImageFont, ImageFilter
from faker import Faker

fake = Faker()

def generate_mock_marksheet(output_img_path, output_json_path, output_txt_path):
    # Set up basic image
    width, height = 800, 1000
    img = Image.new('RGB', (width, height), color=(255, 255, 255))
    draw = ImageDraw.Draw(img)
    
    # Try to load a font, otherwise use default
    try:
        font_title = ImageFont.truetype("arial.ttf", 36)
        font_text = ImageFont.truetype("arial.ttf", 24)
        font_small = ImageFont.truetype("arial.ttf", 18)
    except IOError:
        font_title = ImageFont.load_default()
        font_text = ImageFont.load_default()
        font_small = ImageFont.load_default()

    # Generate random data
    student_name = fake.name()
    enrollment_number = fake.unique.bothify(text='ENR-####-????').upper()
    issue_date = fake.date()
    
    subjects = ["Physics", "Mathematics", "Chemistry", "Computer Science", "English"]
    
    subject_data = []
    for sub in subjects:
        credits = random.randint(2, 4)
        grade_points = random.randint(5, 10)
        subject_data.append({
            "subject": sub,
            "credit_points": credits,
            "grade_points": grade_points
        })

    # Ground truth JSON data exactly matching Pydantic schema later
    ground_truth = {
        "name": student_name,
        "enrollment_number": enrollment_number,
        "subjects": subject_data
    }
    
    # Full text for CER calculation
    full_text_lines = [
        "UNIVERSITY MARKSHEET",
        f"Name: {student_name}",
        f"Enrollment Number: {enrollment_number}",
        "Subject Credit Points Grade Points"
    ]

    # Draw on image
    draw.text((250, 50), "UNIVERSITY MARKSHEET", fill=(0, 0, 0), font=font_title)
    draw.text((50, 150), f"Name: {student_name}", fill=(0, 0, 0), font=font_text)
    draw.text((50, 200), f"Enrollment Number: {enrollment_number}", fill=(0, 0, 0), font=font_text)
    
    draw.text((50, 280), "Subject Credit Points Grade Points", fill=(0, 0, 0), font=font_text)

    y_offset = 350
    for sub in subject_data:
        draw.text((50, y_offset), f"{sub['subject']} {sub['credit_points']} {sub['grade_points']}", fill=(0, 0, 0), font=font_text)
        full_text_lines.append(f"{sub['subject']} {sub['credit_points']} {sub['grade_points']}")
        y_offset += 50
        
    draw.text((50, height - 100), f"Date of Issue: {issue_date} Registrar", fill=(0, 0, 0), font=font_small)
    full_text_lines.append(f"Date of Issue: {issue_date} Registrar")

    # Save outputs (removed rotation/blur to ensure clean OCR extraction for demo)
    img.save(output_img_path)
    with open(output_json_path, 'w') as f:
        json.dump(ground_truth, f, indent=4)
        
    with open(output_txt_path, 'w') as f:
        f.write("\n".join(full_text_lines))
        
    print(f"Generated {output_img_path}, {output_json_path}, {output_txt_path}")


if __name__ == "__main__":
    os.makedirs("test_data", exist_ok=True)
    for i in range(1, 6):
        generate_mock_marksheet(
            f"test_data/marksheet_{i}.png", 
            f"test_data/target_{i}.json",
            f"test_data/target_{i}.txt"
        )
