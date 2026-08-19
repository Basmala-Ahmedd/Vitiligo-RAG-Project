import os
import json
from pypdf import PdfReader
from langchain_text_splitters import RecursiveCharacterTextSplitter

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
PDF_DIR = os.path.join(BASE_DIR, "raw_pdfs")
OUTPUT_FILE = os.path.join(BASE_DIR, "output_chunks.json")

def parse_and_chunk_pdfs():
    all_chunks = []
    text_splitter = RecursiveCharacterTextSplitter(
        chunk_size=700,
        chunk_overlap=120,
        separators=["\n\n", "\n", ". ", " ", ""]
    )

    for file in os.listdir(PDF_DIR):
        if file.endswith(".pdf"):
            pdf_path = os.path.join(PDF_DIR, file)
            reader = PdfReader(pdf_path)
            
            for page_idx, page in enumerate(reader.pages):
                text = page.extract_text() or ""
                if not text.strip():
                    continue
                
                splits = text_splitter.split_text(text)
                for split in splits:
                    all_chunks.append({
                        "text": split.strip(),
                        "source": file,
                        "page": page_idx + 1
                    })

    with open(OUTPUT_FILE, "w", encoding="utf-8") as f:
        json.dump(all_chunks, f, ensure_ascii=False, indent=2)
        
    print(f"[+] Successfully extracted {len(all_chunks)} chunks into {OUTPUT_FILE}")

if __name__ == "__main__":
    parse_and_chunk_pdfs()