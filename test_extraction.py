import sys
import os

# Add current directory to path so imports work
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from services.pdf_extractor import extract_and_chunk_pdf

def main():
    print("Testing PDF extraction...")
    # Using a small words_per_chunk to force multiple chunks for a short text
    chunks = extract_and_chunk_pdf("dummy.pdf", words_per_chunk=15)
    
    print(f"\nTotal chunks extracted: {len(chunks)}")
    print("-" * 40)
    for i, chunk in enumerate(chunks):
        print(f"[{i}] {chunk[:100]}...")
        
    print("\nFull text of first chunk:")
    if chunks:
        print(chunks[0])

if __name__ == "__main__":
    main()
