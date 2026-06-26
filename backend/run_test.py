"""
Standalone test that starts its own server
"""
import subprocess
import sys
import time
import requests
import os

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
    
    process = subprocess.Popen(
        [sys.executable, "-m", "uvicorn", "main:app", "--host", "0.0.0.0", "--port", str(PORT)],
        cwd=BACKEND_DIR,
        env=env,
        stdout=subprocess.PIPE,
        stderr=subprocess.STDOUT,
        text=True,
        bufsize=1
    )
    return process

def wait_for_server(timeout=30):
    """Wait for server to be ready"""
    start = time.time()
    while time.time() - start < timeout:
        try:
            r = requests.get(f"{BASE_URL}/health", timeout=2)
            if r.status_code == 200:
                return True
        except:
            pass
        time.sleep(0.5)
    return False

def create_session():
    """Create a new chat session"""
    r = requests.post(
        f"{BASE_URL}{API}/sessions/start",
        json={"user_id": f"test-{int(time.time())}", "user_name": "Test User", "channel": "web"},
        timeout=10
    )
    return r.json()["session_id"]

def send_message(session_id, text, timeout=120):
    """Send a message and get response"""
    r = requests.post(
        f"{BASE_URL}{API}/sessions/{session_id}/message",
        json={"text": text},
        timeout=timeout
    )
    if r.status_code == 200:
        data = r.json()
        return {
            "success": True,
            "agent": data.get("agent_name", "unknown"),
            "content": data.get("content", "")
        }
    return {"success": False, "error": r.text}

def run_conversation(name, messages, expected_agent):
    """Run a multi-turn conversation"""
    print(f"\n{'='*60}")
    print(f"CONVERSATION: {name}")
    print(f"Expected: {expected_agent}")
    print(f"{'='*60}")
    
    try:
        session_id = create_session()
        print(f"Session: {session_id}")
        
        for i, msg in enumerate(messages, 1):
            print(f"\n[Turn {i}] User: {msg}")
            start = time.time()
            result = send_message(session_id, msg)
            elapsed = time.time() - start
            
            if result["success"]:
                print(f"  Agent: {result['agent']} ({elapsed:.1f}s)")
                # Truncate response for display
                content = result["content"]
                if len(content) > 200:
                    content = content[:200] + "..."
                print(f"  Response: {content}")
            else:
                print(f"  ERROR: {result.get('error', 'Unknown error')[:100]}")
                return False
        
        return True
    except Exception as e:
        print(f"  EXCEPTION: {e}")
        return False

# Test scenarios - 4 turns each
CONVERSATIONS = [
    {
        "name": "Loan Rates Inquiry",
        "expected": "loan",
        "messages": [
            "What are your personal loan rates?",
            "What credit score do I need for the best rate?",
            "Can I get pre-approved?",
            "How do I apply?"
        ]
    },
    {
        "name": "Password Reset",
        "expected": "account",
        "messages": [
            "I need to reset my password",
            "Yes I have access to my email",
            "I got the reset link",
            "It's working now, thanks!"
        ]
    },
    {
        "name": "Charge Dispute",
        "expected": "billing",
        "messages": [
            "I want to dispute a charge",
            "Show me my recent transactions first",
            "Dispute the Amazon charge",
            "How long until I get a refund?"
        ]
    },
    {
        "name": "Fraud Alert",
        "expected": "fraud",
        "messages": [
            "There's a transaction I don't recognize",
            "It's for $500 from a store in Florida",
            "I've never been to Florida",
            "Block my account please"
        ]
    },
    {
        "name": "App Issues",
        "expected": "technical",
        "messages": [
            "The mobile app won't load",
            "I'm on iPhone with latest iOS",
            "I already tried restarting",
            "Reinstalling fixed it, thanks!"
        ]
    }
]

def main():
    print("\n" + "="*70)
    print("MULTI-SPECIALIST CUSTOMER SERVICE - AUTOMATED TEST")
    print("="*70)
    print(f"Testing {len(CONVERSATIONS)} conversations with 4 turns each")
    print("="*70)
    
    # Start server
    print("\n[SETUP] Starting backend server...")
    server = start_server()
    
    try:
        # Wait for server
        print("[SETUP] Waiting for server to be ready...")
        if not wait_for_server(30):
            print("[ERROR] Server failed to start!")
            return
        print("[SETUP] Server is ready!")
        
        # Run tests
        passed = 0
        for conv in CONVERSATIONS:
            success = run_conversation(
                conv["name"],
                conv["messages"],
                conv["expected"]
            )
            if success:
                passed += 1
        
        # Summary
        print("\n" + "="*70)
        print("TEST SUMMARY")
        print("="*70)
        print(f"Conversations completed: {passed}/{len(CONVERSATIONS)}")
        print(f"Total turns: {passed * 4}/{len(CONVERSATIONS) * 4}")
        
    finally:
        # Cleanup
        print("\n[CLEANUP] Stopping server...")
        server.terminate()
        server.wait(timeout=5)
        print("[CLEANUP] Done!")

if __name__ == "__main__":
    main()
