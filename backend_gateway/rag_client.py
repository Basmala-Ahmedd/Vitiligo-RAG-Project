import httpx
from typing import AsyncGenerator

RAG_SERVICE_URL = "http://127.0.0.1:8001/rag/query"

async def stream_rag_response(query: str, mode: str = "clinical", top_k: int = 7) -> AsyncGenerator[str, None]:
    async with httpx.AsyncClient(timeout=60.0) as client:
        async with client.stream(
            "POST",
            RAG_SERVICE_URL,
            json={"query": query, "mode": mode, "top_k": top_k}
        ) as response:
            async for chunk in response.aiter_text():
                yield chunk