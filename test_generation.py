import sys
import os
import asyncio

# Add current directory to path so imports work
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from models.database import SessionLocal, Source, Chunk
from services.llm_service import generate_questions_for_chunk

async def main():
    print("Testing LLM string generation directly...")
    
    # Let's get the first chunk from the db
    db = SessionLocal()
    chunk = db.query(Chunk).first()
    
    if not chunk:
        print("No chunks found in the database. Did you run Phase 2 ingest first?")
        db.close()
        return
        
    print(f"Found chunk ID {chunk.id} from source ID {chunk.source_id}")
    print(f"Chunk text prefix: {chunk.text[:50]}...")
    
    print("\nCalling LLM Service...")
    questions = await generate_questions_for_chunk(chunk.text, num_questions=2)
    
    print("\nResult:")
    import json
    print(json.dumps(questions, indent=2))
    
    db.close()

if __name__ == "__main__":
    asyncio.run(main())
