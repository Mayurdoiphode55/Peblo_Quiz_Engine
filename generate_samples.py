import sys
import os
import requests
import json
import time

# Add current directory to path so imports work
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

BASE_URL = "http://127.0.0.1:8000"
OUTPUT_DIR = os.path.join(os.path.dirname(os.path.abspath(__file__)), "sample_outputs")

def save_json(filename: str, data: dict | list):
    filepath = os.path.join(OUTPUT_DIR, filename)
    with open(filepath, "w") as f:
        json.dump(data, f, indent=2)
    print(f"Saved {filepath}")

def generate_samples():
    print("Testing Full Flow to Generate Samples...")
    
    # Ensure dummy PDF exists (we created this in Phase 2)
    if not os.path.exists("dummy.pdf"):
        print("dummy.pdf not found. Please run create_dummy_pdf.py first.")
        return
        
    # 1. Ingest PDF
    print("\n--- 1. POST /ingest ---")
    with open("dummy.pdf", "rb") as f:
        files = {"file": ("dummy.pdf", f, "application/pdf")}
        data = {"subject": "Computer Science", "grade": "High School"}
        ingest_resp = requests.post(f"{BASE_URL}/ingest", files=files, data=data)
        
    ingest_data = ingest_resp.json()
    save_json("post_ingest_response.json", ingest_data)
    source_id = ingest_data.get("source_id")
    
    if not source_id:
        print("Failed to ingest document")
        return
        
    # 2. Generate Quiz
    print("\n--- 2. POST /quiz/generate ---")
    gen_payload = {
        "source_id": source_id,
        "questions_per_chunk": 2
    }
    # Save the request payload sample as well
    save_json("post_generate_quiz_request.json", gen_payload)
    
    gen_resp = requests.post(f"{BASE_URL}/quiz/generate", json=gen_payload)
    gen_data = gen_resp.json()
    save_json("post_generate_quiz_response.json", gen_data)
    
    # 3. Retrieve Quiz (Adaptive query with stringency via student_id)
    print("\n--- 3. GET /quiz ---")
    quiz_resp = requests.get(f"{BASE_URL}/quiz", params={"student_id": "test_student_1", "limit": 2})
    quiz_data = quiz_resp.json()
    save_json("get_quiz_response.json", quiz_data)
    
    if not quiz_data:
        print("No questions retrieved. Aborting further steps.")
        return
        
    question_id = quiz_data[0]["id"]
    
    # 4. Submit Answer
    print("\n--- 4. POST /answers/submit ---")
    submit_payload = {
        "student_id": "test_student_1",
        "question_id": question_id,
        "selected_answer": "This is a dummy answer to force an incorrect submission"
    }
    save_json("post_submit_answer_request.json", submit_payload)
    
    submit_resp = requests.post(f"{BASE_URL}/answers/submit", json=submit_payload)
    submit_data = submit_resp.json()
    save_json("post_submit_answer_response.json", submit_data)
    
    # 5. Check Progress
    print("\n--- 5. GET /answers/progress/{student_id} ---")
    prog_resp = requests.get(f"{BASE_URL}/answers/progress/test_student_1")
    prog_data = prog_resp.json()
    save_json("get_student_progress_response.json", prog_data)
    
    print("\nSequence completed successfully! All sample JSONs have been saved.")

if __name__ == "__main__":
    generate_samples()
