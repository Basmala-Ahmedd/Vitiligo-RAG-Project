from fastapi import APIRouter
from fastapi.responses import StreamingResponse
from pydantic import BaseModel
import requests

router = APIRouter()
RAG_SERVICE_URL = "http://127.0.0.1:8001/rag/query"

class ChatRequest(BaseModel):
    query: str
    mode: str = "clinical"
    top_k: int = 7

@router.post("/stream")
async def chat_stream(req: ChatRequest):
    def event_generator():
        try:
            with requests.post(
                RAG_SERVICE_URL,
                json={"query": req.query, "mode": req.mode, "top_k": req.top_k},
                stream=True,
                timeout=60.0
            ) as resp:
                for chunk in resp.iter_content(chunk_size=1024, decode_unicode=True):
                    if chunk:
                        yield chunk
        except Exception as e:
            yield f'data: {{"type": "token", "payload": "Connection to RAG service failed: {str(e)}"}}\n\n'
            yield "data: [DONE]\n\n"

    return StreamingResponse(
        event_generator(),
        media_type="text/event-stream",
        headers={
            "Cache-Control": "no-cache",
            "X-Accel-Buffering": "no",
            "Connection": "keep-alive"
        }
    )