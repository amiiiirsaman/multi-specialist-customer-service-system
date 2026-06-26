"""
Debug test - check where the hang occurs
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
        [sys.executable, "-m", "uvicorn", "main:app", "--host", "0.0.0.0", "--port", str(PORT)],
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
        # Test 1: Health check
        print("\n1. Health check...")
        r = requests.get(f"{BASE_URL}/health", timeout=5)
        print(f"   Health: {r.status_code}")
        
        # Test 2: Create first session
        print("\n2. Create session 1...")
        r = requests.post(f"{BASE_URL}{API}/sessions/start", 
            json={"user_id": "test1", "user_name": "Test", "channel": "web"}, timeout=10)
        sid1 = r.json()["session_id"]
        print(f"   Session 1: {sid1}")
        
        # Test 3: Send first message
        print("\n3. Send message 1...")
        start = time.time()
        r = requests.post(f"{BASE_URL}{API}/sessions/{sid1}/message",
            json={"text": "hello"}, timeout=120)
        print(f"   Response 1: {r.status_code} ({time.time()-start:.1f}s)")
        if r.status_code == 200:
            print(f"   Agent: {r.json().get('agent_name')}")
        
        # Test 4: Create second session (this might hang)
        print("\n4. Create session 2...")
        start = time.time()
        r = requests.post(f"{BASE_URL}{API}/sessions/start",
            json={"user_id": "test2", "user_name": "Test", "channel": "web"}, timeout=30)
        print(f"   Session 2: {r.status_code} ({time.time()-start:.1f}s)")
        
        # Test 5: Health check again
        print("\n5. Health check again...")
        r = requests.get(f"{BASE_URL}/health", timeout=10)
        print(f"   Health: {r.status_code}")
        
        # Test 6: Send second message
        if r.status_code == 200:
            sid2 = r.json()["session_id"] if "session_id" in r.json() else None
            if not sid2:
                # Try to create session again
                r = requests.post(f"{BASE_URL}{API}/sessions/start",
                    json={"user_id": "test3", "user_name": "Test", "channel": "web"}, timeout=30)
                sid2 = r.json().get("session_id")
                print(f"   New session: {sid2}")
            
            if sid2:
                print("\n6. Send message 2...")
                start = time.time()
                r = requests.post(f"{BASE_URL}{API}/sessions/{sid2}/message",
                    json={"text": "hi"}, timeout=120)
                print(f"   Response 2: {r.status_code} ({time.time()-start:.1f}s)")
        
    except requests.exceptions.Timeout as e:
        print(f"\n*** TIMEOUT: {e}")
    except Exception as e:
        print(f"\n*** ERROR: {e}")
    finally:
        print("\nStopping server...")
        server.terminate()
        server.wait(timeout=5)

if __name__ == "__main__":
    main()
