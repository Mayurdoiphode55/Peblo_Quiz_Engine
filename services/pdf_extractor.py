import pdfplumber
import re

def clean_text(text: str) -> str:
    # Remove extra whitespace and blank lines
    text = re.sub(r'\n+', '\n', text)
    text = re.sub(r'[ \t]+', ' ', text)
    return text.strip()

def chunk_text(text: str, words_per_chunk: int = 400) -> list[str]:
    words = text.split()
    chunks = []
    
    for i in range(0, len(words), words_per_chunk):
        chunk_words = words[i:i + words_per_chunk]
        chunks.append(" ".join(chunk_words))
        
    return chunks

def extract_and_chunk_pdf(file_path: str, words_per_chunk: int = 400) -> list[str]:
    full_text = []
    
    with pdfplumber.open(file_path) as pdf:
        for page in pdf.pages:
            page_text = page.extract_text()
            if page_text:
                full_text.append(page_text)
                
    combined_text = "\n".join(full_text)
    cleaned_text = clean_text(combined_text)
    
    return chunk_text(cleaned_text, words_per_chunk)
