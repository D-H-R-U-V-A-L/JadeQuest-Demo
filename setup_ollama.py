import os
import urllib.request
import json
import zipfile
import subprocess
import time
import sys

def download_ollama():
    print("Fetching latest Ollama release for Windows...")
    api_url = "https://api.github.com/repos/ollama/ollama/releases/latest"
    
    req = urllib.request.Request(api_url, headers={'User-Agent': 'Mozilla/5.0'})
    with urllib.request.urlopen(req) as response:
        data = json.loads(response.read().decode())
        
    assets = data.get("assets", [])
    download_url = None
    for asset in assets:
        if asset["name"] == "ollama-windows-amd64.zip":
            download_url = asset["browser_download_url"]
            break
            
    if not download_url:
        print("Could not find Windows zip release for Ollama.")
        sys.exit(1)
        
    zip_path = "ollama-windows-amd64.zip"
    print(f"Downloading {download_url}...")
    urllib.request.urlretrieve(download_url, zip_path)
    
    print("Extracting Ollama...")
    with zipfile.ZipFile(zip_path, 'r') as zip_ref:
        zip_ref.extractall(".")
        
    print("Ollama downloaded successfully.")
    
def start_ollama_and_pull_model(model_name="qwen2.5:0.5b"):
    ollama_exe = os.path.join(os.getcwd(), "ollama.exe")
    if not os.path.exists(ollama_exe):
        print("ollama.exe not found!")
        sys.exit(1)
        
    print("Starting Ollama server...")
    # Start server in background
    # We use subprocess.Popen
    server_process = subprocess.Popen([ollama_exe, "serve"], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    
    # Wait a moment for server to start
    time.sleep(5)
    
    print(f"Pulling model {model_name}... (This might take a few minutes)")
    # Run pull command synchronously
    subprocess.run([ollama_exe, "pull", model_name], check=True)
    print(f"Model {model_name} pulled successfully.")
    
    return server_process

if __name__ == "__main__":
    if not os.path.exists("ollama.exe"):
        download_ollama()
    
    try:
        proc = start_ollama_and_pull_model("qwen2.5:0.5b")
        print("Ollama server is running. You can now run evaluate.py.")
        print("Press Ctrl+C to stop the Ollama server.")
        proc.wait()
    except KeyboardInterrupt:
        print("Stopping Ollama server...")
        proc.terminate()
