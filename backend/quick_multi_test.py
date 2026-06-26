"""
Quick multi-conversation test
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
        if "ready to serve" in line.lower() or "uvicorn running" in line.lower():
            time.sleep(2)
            return process
    return process


def run_conversation(conv_id, messages):
    """Run a single conversation"""
    # Create session
    r = requests.post(f"{BASE_URL}{API}/sessions/start", 
        json={"user_id": f"user{conv_id}", "user_name": f"User {conv_id}", "channel": "web"}, 
        timeout=30)
    if r.status_code != 200:
        print(f"  [FAIL] Session creation failed: {r.status_code}")
        return False
    
    sid = r.json()["session_id"]
    print(f"  Session: {sid[:8]}...")
    
    for i, msg in enumerate(messages, 1):
        start = time.time()
        r = requests.post(f"{BASE_URL}{API}/sessions/{sid}/message",
            json={"text": msg}, timeout=120)
        duration = time.time() - start
        
        if r.status_code != 200:
            print(f"    Turn {i}: [FAIL] {r.status_code}")
            return False
        
        agent = r.json().get("agent_name", "Unknown")
        print(f"    Turn {i}: {agent} ({duration:.1f}s)")
    
    return True


def main():
    print("=" * 60)
    print("QUICK MULTI-CONVERSATION TEST")
    print("=" * 60)
    
    conversations = [
        ("Loan Inquiry", ["What are your personal loan rates?", "What about home loans?"]),
        ("Billing Question", ["I have a question about my last bill", "Can you explain the late fee?"]),
        ("Tech Support", ["My mobile app keeps crashing", "I've tried reinstalling"]),
        ("Account Help", ["I need to update my address", "And also my phone number"]),
        ("General", ["What services do you offer?", "Tell me more about rewards"]),
    ]
    
    print("\nStarting server...")
    server = start_server()
    time.sleep(3)
    
    passed = 0
    failed = 0
    
    try:
        for i, (name, messages) in enumerate(conversations, 1):
            print(f"\n[{i}/{len(conversations)}] {name}")
            if run_conversation(i, messages):
                passed += 1
                print(f"  [PASS]")
            else:
                failed += 1
                print(f"  [FAIL]")
        
        print("\n" + "=" * 60)
        print(f"RESULTS: {passed} passed, {failed} failed")
        print("=" * 60)
        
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
