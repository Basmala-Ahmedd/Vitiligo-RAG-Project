from fastapi import APIRouter
from typing import List, Dict

router = APIRouter()

# In-memory mock session storage (can be replaced with SQLite/PostgreSQL)
sessions_db: Dict[str, List[Dict[str, str]]] = {}

@router.get("/{session_id}")
async def get_session_history(session_id: str):
    return {"session_id": session_id, "messages": sessions_db.get(session_id, [])}

@router.delete("/{session_id}")
async def clear_session_history(session_id: str):
    if session_id in sessions_db:
        sessions_db[session_id] = []
    return {"status": "success", "message": f"Session {session_id} cleared"}