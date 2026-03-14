import os
import json
import logging
from groq import AsyncGroq
from dotenv import load_dotenv

load_dotenv()

# Initialize Groq client
api_key = os.getenv("GROQ_API_KEY")
client = AsyncGroq(api_key=api_key) if api_key else None
# Using smaller versatile model by default or fallback
MODEL = "llama-3.3-70b-versatile"

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

async def generate_questions_for_chunk(chunk_text: str, num_questions: int = 3) -> list[dict]:
    # Re-check API key dynamically in case user just added it to .env
    load_dotenv(override=True)
    api_key = os.getenv("GROQ_API_KEY")
    current_client = AsyncGroq(api_key=api_key) if api_key else None
    
    if not current_client:
        logger.warning("Groq API key not configured. Mocking response.")
        return mock_questions(num_questions)

    prompt = f"""You are an educational quiz generator for school students.
Given the following educational content, generate {num_questions} quiz questions.
Mix the types: include MCQ, TrueFalse, and FillBlank questions.

Return ONLY a valid JSON array. No explanation, no markdown, no backticks.
Each object must have exactly these fields:
- "question": string
- "type": one of "MCQ", "TrueFalse", "FillBlank"
- "options": array of 4 strings for MCQ, ["True", "False"] for TrueFalse, null for FillBlank
- "answer": string (exact correct answer)
- "difficulty": one of "easy", "medium", "hard"

Content:
{chunk_text}
"""
    
    # Try normal extraction
    questions = await _call_groq(current_client, prompt)
    if questions is not None:
        return questions
        
    # Retry with stricter prompt
    logger.info("Retrying quiz generation with stricter JSON prompt.")
    strict_prompt = prompt + "\n\nCRITICAL: You MUST return ONLY JSON. Do not return ```json or any other formatting."
    questions = await _call_groq(current_client, strict_prompt)
    
    if questions is not None:
        return questions
        
    logger.error("Failed to parse questions as JSON after retry.")
    return []

async def _call_groq(current_client: AsyncGroq, prompt: str) -> list[dict] | None:
    try:
        response = await current_client.chat.completions.create(
            messages=[
                {
                    "role": "user",
                    "content": prompt,
                }
            ],
            model=MODEL,
            temperature=0.3, # Low temperature for more structured, predictable output
        )
        
        content = response.choices[0].message.content.strip()
        
        # Strip away any potential markdown formatting the LLM might stubbornly include
        if content.startswith("```json"):
            content = content[7:]
        elif content.startswith("```"):
            content = content[3:]
            
        if content.endswith("```"):
            content = content[:-3]
            
        return json.loads(content.strip())
        
    except json.JSONDecodeError as e:
        logger.warning(f"Failed to parse JSON from LLM: {e}")
        return None
    except Exception as e:
        logger.error(f"Error calling Groq API: {e}")
        return None

def mock_questions(num_questions: int) -> list[dict]:
    """Mock fallback if no API key is set."""
    return [
        {
            "question": "What is the capital of France?",
            "type": "MCQ",
            "options": ["London", "Berlin", "Paris", "Madrid"],
            "answer": "Paris",
            "difficulty": "easy"
        }
    ] * num_questions
