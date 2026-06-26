"""
Simple synchronous test with detailed error output
"""
import subprocess
import sys
import time
import requests
import os
import traceback

# Configuration
BACKEND_DIR = r"d:\ai_Agentic_Multi-Specialist_Customer_Service_System\backend"
PORT = 8001
BASE_URL = f"http://localhost:{PORT}"
API = "/api/v1"

def start_server():
    """Start the backend server as a subprocess"""
    env = os.environ.copy()
    env["USE_SQLITE"] = "true"
    env["PYTHONIOENCODING"] = "utf-8"
    
    print(f"Starting server in: {BACKEND_DIR}")
    process = subprocess.Popen(
        [sys.executable, "-m", "uvicorn", "main:app", "--host", "0.0.0.0", "--port", str(PORT)],
        cwd=BACKEND_DIR,
        env=env,
        stdout=subprocess.PIPE,
        stderr=subprocess.STDOUT,
        text=True,
        bufsize=1
    )
    
    # Wait for startup message
    print("Waiting for startup...")
    start = time.time()
    while time.time() - start < 30:
        line = process.stdout.readline()
        if line:
            print(f"  > {line.rstrip()}")
            if "ready to serve" in line.lower() or "uvicorn running" in line.lower():
                print("Server started!")
                return process
        if process.poll() is not None:
            print(f"Server exited with code: {process.returncode}")
            return None
    
    print("Timeout waiting for server")
    return None

def test_single_message():
    """Test a single message"""
    print("\n--- Creating session ---")
    try:
        r = requests.post(
            f"{BASE_URL}{API}/sessions/start",
            json={"user_id": "test1", "user_name": "Test", "channel": "web"},
            timeout=10
        )
        print(f"Session response: {r.status_code}")
        session_id = r.json()["session_id"]
        print(f"Session ID: {session_id}")
    except Exception as e:
        print(f"Session creation failed: {e}")
        return False
    
    print("\n--- Sending message ---")
    try:
        r = requests.post(
            f"{BASE_URL}{API}/sessions/{session_id}/message",
            json={"text": "What are your personal loan rates?"},
            timeout=180
        )
        print(f"Message response: {r.status_code}")
        if r.status_code == 200:
            data = r.json()
            print(f"Agent: {data.get('agent_name', 'unknown')}")
            print(f"Response: {data.get('content', '')[:400]}")
            return True
        else:
            print(f"Error: {r.text}")
            return False
    except Exception as e:
        print(f"Message failed: {e}")
        traceback.print_exc()
        return False

def main():
    print("="*60)
    print("SIMPLE TEST")
    print("="*60)
    
    server = start_server()
    if not server:
        print("Failed to start server!")
        return
    
    try:
        # Give server extra time
        print("Waiting 3 more seconds...")
        time.sleep(3)
        
        # Test health
        print("\n--- Testing health ---")
        try:
            r = requests.get(f"{BASE_URL}/health", timeout=5)
            print(f"Health: {r.json()}")
        except Exception as e:
            print(f"Health check failed: {e}")
        
        # Test message
        result = test_single_message()
        print(f"\nTest {'PASSED' if result else 'FAILED'}")
        
    finally:
        print("\nStopping server...")
        server.terminate()
        try:
            server.wait(timeout=5)
        except:
            server.kill()
        print("Done!")

if __name__ == "__main__":
    main()
