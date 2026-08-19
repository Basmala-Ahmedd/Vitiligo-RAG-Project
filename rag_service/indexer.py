import os
import json
import chromadb
from chromadb.utils import embedding_functions

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
ROOT_DIR = os.path.dirname(BASE_DIR)
CHUNKS_FILE = os.path.join(ROOT_DIR, "data", "output_chunks.json")
CHROMA_DIR = os.path.join(BASE_DIR, "chroma_db")

def build_index():
    if not os.path.exists(CHUNKS_FILE):
        print(f"[!] Error: {CHUNKS_FILE} not found. Run 'python data/parser.py' first.")
        return

    print(f"[*] Reading chunks from: {CHUNKS_FILE}")
    with open(CHUNKS_FILE, "r", encoding="utf-8") as f:
        chunks = json.load(f)

    print(f"[*] Loaded {len(chunks)} chunks. Indexing into ChromaDB at {CHROMA_DIR}...")
    
    # 1. Initialize persistent Chroma client
    client = chromadb.PersistentClient(path=CHROMA_DIR)
    embed_fn = embedding_functions.SentenceTransformerEmbeddingFunction(
        model_name="BAAI/bge-small-en-v1.5"
    )

    # 2. Reset collection cleanly
    try:
        client.delete_collection("vitiligo_knowledge")
    except Exception:
        pass

    collection = client.get_or_create_collection(
        name="vitiligo_knowledge",
        embedding_function=embed_fn
    )

    documents = []
    metadatas = []
    ids = []

    # 3. Flexible metadata parsing to prevent KeyError
    for idx, c in enumerate(chunks):
        text = c.get("text") or c.get("page_content") or ""
        if not text.strip():
            continue
            
        source = c.get("source") or c.get("metadata", {}).get("source") or "Medical Guideline"
        page = c.get("page") or c.get("metadata", {}).get("page") or 1

        documents.append(text)
        metadatas.append({"source": str(source), "page": int(page)})
        ids.append(f"doc_{idx}")

    # 4. Batch indexing
    batch_size = 250
    for i in range(0, len(documents), batch_size):
        collection.add(
            documents=documents[i:i+batch_size],
            metadatas=metadatas[i:i+batch_size],
            ids=ids[i:i+batch_size]
        )
        print(f" -> Indexed {min(i+batch_size, len(documents))}/{len(documents)} vectors...")

    print(f"[SUCCESS] Indexing complete! ChromaDB saved to: {CHROMA_DIR}")

if __name__ == "__main__":
    build_index()