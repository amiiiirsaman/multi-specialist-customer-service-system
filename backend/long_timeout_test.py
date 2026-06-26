"""
Test with much longer timeouts
"""
import subprocess
import sys
import time
import requests
import os

BACKEND_DIR = r"d:\ai_Agentic_Multi-Specialist_Customer_Service_System\backend"
PORT = 8001
BASE_URL = f"http://localhost:{PORT}"
API = "/api/v1"

def start_server():
    env = os.environ.copy()
    env["USE_SQLITE"] = "true"
    env["PYTHONIOENCODING"] = "utf-8"
    
    process = subprocess.Popen(
        [sys.executable, "-m", "uvicorn", "main:app", 
         "--host", "0.0.0.0", "--port", str(PORT)],
        cwd=BACKEND_DIR,
        env=env,
        stdout=subprocess.PIPE,
        stderr=subprocess.STDOUT,
        text=True
    )
    
    start = time.time()
    while time.time() - start < 30:
        line = process.stdout.readline()
        print(f"  > {line.rstrip()}")
        if "uvicorn running" in line.lower():
            return process
    return process


def main():
    print("Starting server...")
    server = start_server()
    time.sleep(3)
    
    try:
        # Test sequence with very long timeouts
        print("\n1. Health check...")
        r = requests.get(f"{BASE_URL}/health", timeout=60)
        print(f"   Status: {r.status_code}")
        
        print("\n2. Create session...")
        r = requests.post(f"{BASE_URL}{API}/sessions/start", 
            json={"user_id": "test1", "user_name": "Test", "channel": "web"}, timeout=60)
        sid = r.json()["session_id"]
        print(f"   Session: {sid}")
        
        print("\n3. Send message (may take a while)...")
        start = time.time()
        r = requests.post(f"{BASE_URL}{API}/sessions/{sid}/message",
            json={"text": "hello"}, timeout=300)
        print(f"   Response: {r.status_code} ({time.time()-start:.1f}s)")
        if r.status_code == 200:
            print(f"   Agent: {r.json().get('agent_name')}")
        
        print("\n4. Wait 5 seconds...")
        time.sleep(5)
        
        print("\n5. Create second session (testing if server recovers)...")
        start = time.time()
        r = requests.post(f"{BASE_URL}{API}/sessions/start",
            json={"user_id": "test2", "user_name": "Test", "channel": "web"}, timeout=120)
        print(f"   Status: {r.status_code} ({time.time()-start:.1f}s)")
        
        if r.status_code == 200:
            sid2 = r.json()["session_id"]
            print(f"   Session: {sid2}")
            
            print("\n6. Send second message...")
            start = time.time()
            r = requests.post(f"{BASE_URL}{API}/sessions/{sid2}/message",
                json={"text": "hi"}, timeout=300)
            print(f"   Response: {r.status_code} ({time.time()-start:.1f}s)")
        
        print("\nTest complete!")
        
    except requests.exceptions.Timeout as e:
        print(f"\n*** TIMEOUT: {e}")
    except Exception as e:
        print(f"\n*** ERROR: {e}")
        import traceback
        traceback.print_exc()
    finally:
        print("\nStopping server...")
        server.terminate()
        server.wait(timeout=5)

if __name__ == "__main__":
    main()
