import os
import tempfile
from fastapi import APIRouter, Depends, UploadFile, File, Form, HTTPException
from sqlalchemy.orm import Session
from pydantic import BaseModel

from models.database import get_db, Source, Chunk
from services.pdf_extractor import extract_and_chunk_pdf

router = APIRouter(prefix="/ingest", tags=["ingestion"])

class IngestResponse(BaseModel):
    source_id: int
    num_chunks: int
    preview: str

@router.post("", response_model=IngestResponse)
async def ingest_pdf(
    file: UploadFile = File(...),
    subject: str = Form(...),
    grade: str = Form(...),
    db: Session = Depends(get_db)
):
    if not file.filename.endswith(".pdf"):
        raise HTTPException(status_code=400, detail="File must be a PDF")

    # Save uploaded file to a temporary file
    try:
        with tempfile.NamedTemporaryFile(delete=False, suffix=".pdf") as tmp:
            content = await file.read()
            tmp.write(content)
            tmp_path = tmp.name
            
        # Extract and chunk
        chunks = extract_and_chunk_pdf(tmp_path)
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to process PDF: {str(e)}")
    finally:
        # Cleanup temp file
        if os.path.exists(tmp_path):
            os.remove(tmp_path)

    if not chunks:
        raise HTTPException(status_code=400, detail="No extractable text found in PDF")

    # Save to database
    db_source = Source(
        filename=file.filename,
        subject=subject,
        grade=grade
    )
    db.add(db_source)
    db.commit()
    db.refresh(db_source)

    for idx, text in enumerate(chunks):
        db_chunk = Chunk(
            source_id=db_source.id,
            chunk_index=idx,
            topic=subject,  # Using subject as a proxy for topic for now
            text=text
        )
        db.add(db_chunk)
        
    db.commit()

    return IngestResponse(
        source_id=db_source.id,
        num_chunks=len(chunks),
        preview=chunks[0][:200] + "..." if len(chunks[0]) > 200 else chunks[0]
    )
