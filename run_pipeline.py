import multiprocessing
import uvicorn
from worker import start_workers

def run_server():
    uvicorn.run("app:app", host="0.0.0.0", port=8000, log_level="info")

if __name__ == "__main__":
    print("Starting Local Document Processing Pipeline...")
    
    # 1. Start background workers
    cpu_proc, gpu_proc = start_workers()
    
    # 2. Start API server
    server_proc = multiprocessing.Process(target=run_server)
    server_proc.start()
    
    try:
        server_proc.join()
        cpu_proc.join()
        gpu_proc.join()
    except KeyboardInterrupt:
        print("\nShutting down pipeline...")
        server_proc.terminate()
        cpu_proc.terminate()
        gpu_proc.terminate()
