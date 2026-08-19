import subprocess
import sys
import time

def run_all():
    print("[*] Starting Vitiligo Assistant Microservices...")

    # 1. Start RAG Microservice (Port 8001)
    rag_process = subprocess.Popen(
        [sys.executable, "-m", "uvicorn", "rag_service.api:app", "--host", "127.0.0.1", "--port", "8001"]
    )
    print(" -> [1/3] RAG Microservice launched on http://127.0.0.1:8001")
    
    # انتظار 5 ثوانٍ كاملة لضمان تحميل الـ ChromaDB والـ Weights واستقرار البورت قبل فتح الـ Gateway
    time.sleep(5)  

    # 2. Start Backend Gateway (Port 8000)
    gateway_process = subprocess.Popen(
        [sys.executable, "-m", "uvicorn", "backend_gateway.main:app", "--host", "127.0.0.1", "--port", "8000"]
    )
    print(" -> [2/3] Backend Gateway launched on http://127.0.0.1:8000")
    time.sleep(2)

    # 3. Start Frontend (Port 5173)
    frontend_process = subprocess.Popen(
        "npm run dev",
        cwd="frontend",
        shell=True
    )
    print(" -> [3/3] Frontend Dev Server launched on http://localhost:5173")

    print("\n" + "=" * 60)
    print(" [SUCCESS] All 3 microservices are running simultaneously!")
    print(" Press Ctrl + C to stop all servers cleanly.")
    print("=" * 60 + "\n")

    try:
        while True:
            time.sleep(1)
    except KeyboardInterrupt:
        print("\n[*] Shutting down all processes...")
        rag_process.terminate()
        gateway_process.terminate()
        frontend_process.terminate()
        print("[+] All services stopped cleanly.")

if __name__ == "__main__":
    run_all()