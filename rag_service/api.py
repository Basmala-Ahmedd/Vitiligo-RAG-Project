import sys
import os

# إضافة مجلد السيرفر والمسار الرئيسي لـ sys.path
CURRENT_DIR = os.path.dirname(os.path.abspath(__file__))
ROOT_DIR = os.path.dirname(CURRENT_DIR)
for path in [CURRENT_DIR, ROOT_DIR]:
    if path not in sys.path:
        sys.path.insert(0, path)

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import StreamingResponse
from pydantic import BaseModel

try:
    from rag_service.retriever import retrieve_evidence
    from rag_service.generator import generate_rag_stream
except ImportError:
    from retriever import retrieve_evidence
    from generator import generate_rag_stream

app = FastAPI(title="Vitiligo RAG Microservice", version="1.0")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

class QueryRequest(BaseModel):
    query: str
    mode: str = "clinical"
    top_k: int = 7

@app.post("/rag/query")
@app.post("/rag/stream")
async def query_rag_service(req: QueryRequest):
    evidence_docs = retrieve_evidence(req.query, top_k=req.top_k)
    return StreamingResponse(
        generate_rag_stream(req.query, req.mode, evidence_docs),
        media_type="text/event-stream",
        headers={
            "Cache-Control": "no-cache",
            "X-Accel-Buffering": "no",
            "Connection": "keep-alive"
        }
    )

@app.get("/health")
def health_check():
    return {"status": "RAG microservice is running actively"}