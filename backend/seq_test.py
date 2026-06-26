"""
Simple sequential test with one conversation at a time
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

# Just 5 simple single-turn tests
TESTS = [
    ("What are your personal loan rates?", "loan"),
    ("I need to reset my password", "account"),
    ("Show me my recent transactions", "billing"),
    ("Someone made a fraudulent charge", "fraud"),
    ("The app keeps crashing", "technical"),
]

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
    
    # Wait for ready
    start = time.time()
    while time.time() - start < 30:
        line = process.stdout.readline()
        if "uvicorn running" in line.lower():
            print("Server ready!")
            return process
    return process


def test_single(query, expected):
    print(f"\nQuery: {query}")
    print(f"Expected: {expected}")
    
    try:
        # Create session
        r = requests.post(
            f"{BASE_URL}{API}/sessions/start",
            json={"user_id": f"t-{int(time.time())}", "user_name": "T", "channel": "web"},
            timeout=10
        )
        sid = r.json()["session_id"]
        print(f"Session: {sid}")
        
        # Send message
        start = time.time()
        r = requests.post(
            f"{BASE_URL}{API}/sessions/{sid}/message",
            json={"text": query},
            timeout=300  # 5 minutes
        )
        elapsed = time.time() - start
        
        if r.status_code == 200:
            data = r.json()
            agent = data.get("agent_name", "unknown")
            content = data.get("content", "")[:200]
            print(f"Agent: {agent} ({elapsed:.1f}s)")
            print(f"Response: {content}")
            return expected.lower() in agent.lower()
        else:
            print(f"Error: {r.text[:100]}")
            return False
            
    except Exception as e:
        print(f"Exception: {e}")
        return False


def main():
    print("="*60)
    print("SIMPLE SEQUENTIAL TEST")
    print("="*60)
    
    server = start_server()
    time.sleep(5)
    
    passed = 0
    try:
        for query, expected in TESTS:
            result = test_single(query, expected)
            if result:
                passed += 1
                print("PASS")
            else:
                print("FAIL")
            
            # Wait between tests
            print("\nWaiting 3 seconds...")
            time.sleep(3)
        
        print(f"\n\nFINAL: {passed}/{len(TESTS)} passed")
        
    finally:
        print("\nStopping server...")
        server.terminate()
        server.wait(timeout=5)


if __name__ == "__main__":
    main()
