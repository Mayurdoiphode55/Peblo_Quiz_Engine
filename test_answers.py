import sys
import os
import requests

# Add current directory to path so imports work
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

BASE_URL = "http://127.0.0.1:8000"

def test_flow():
    print("Testing Answers and Quiz Flow...")
    
    # Get a quiz
    try:
        response = requests.get(f"{BASE_URL}/quiz")
        if response.status_code == 200:
            questions = response.json()
            print(f"Got {len(questions)} questions")
            if not questions:
                print("No questions found. Did you run the generation test?")
                return
                
            first_q = questions[0]
            print(f"\nQuestion {first_q['id']}: {first_q['question_text']}")
            
            # Submit an answer
            # We don't know the exact answer here, so this will likely be marked incorrect, which is fine for testing
            mock_answer = "Some mock answer"
            print(f"\nSubmitting answer: {mock_answer}")
            
            submit_resp = requests.post(
                f"{BASE_URL}/answers/submit",
                json={
                    "student_id": "student_123",
                    "question_id": first_q['id'],
                    "selected_answer": mock_answer
                }
            )
            print(f"Submit Response: {submit_resp.json()}")
            
            # Get Progress
            prog_resp = requests.get(f"{BASE_URL}/answers/progress/student_123")
            print(f"\nProgress Response: {prog_resp.json()}")
            
        else:
            print(f"Failed to get quiz: {response.text}")
            
    except Exception as e:
        print(f"Error testing flow: {e}")

if __name__ == "__main__":
    test_flow()
