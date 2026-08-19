import sys
import os

# Ensure the root project path is in sys.path
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
ROOT_DIR = os.path.dirname(BASE_DIR)
if ROOT_DIR not in sys.path:
    sys.path.insert(0, ROOT_DIR)

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from backend_gateway.routers import chat, history

app = FastAPI(
    title="Vitiligo AI Assistant Gateway",
    version="1.0",
    description="Main Backend Gateway proxying requests to RAG Microservice"
)

# Enable CORS for all local frontend ports
app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        "http://localhost:5173",
        "http://127.0.0.1:5173",
        "http://localhost:3000",
        "*"
    ],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Include Routers
app.include_router(chat.router, prefix="/api/chat", tags=["Chat"])
app.include_router(history.router, prefix="/api/history", tags=["History"])

@app.get("/")
def root():
    return {"message": "Vitiligo AI Backend Gateway is running actively"}

@app.get("/health")
def health_check():
    return {"status": "healthy", "port": 8000}