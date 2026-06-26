"""
Quick test of multi-specialist system - 10 scenarios
"""
import requests
import time

BASE_URL = "http://localhost:8001"
API = "/api/v1"

def create_session():
    r = requests.post(f"{BASE_URL}{API}/sessions/start", 
        json={"user_id": f"test-{time.time()}", "user_name": "Test", "channel": "web"},
        timeout=10)
    return r.json()["session_id"]

def send_message(session_id, text):
    r = requests.post(f"{BASE_URL}{API}/sessions/{session_id}/message",
        json={"text": text},
        timeout=120)
    if r.status_code == 200:
        data = r.json()
        return {
            "agent": data.get("agent_name", "unknown"),
            "content": data.get("content", "")[:300]
        }
    return {"error": r.text}

tests = [
    ("What are your personal loan rates?", "loan"),
    ("I need to reset my password", "account"),
    ("I want to dispute a charge from last week", "billing"),
    ("My credit card was stolen", "credit_card"),
    ("I think there's fraud on my account", "fraud"),
    ("The mobile app keeps crashing", "technical"),
    ("I want a quote for auto insurance", "insurance"),
    ("Check my investment portfolio", "investment"),
    ("I've been on hold for 2 hours, this is unacceptable!", "complaints"),
    ("What was my last transaction?", "transaction")
]

print("="*60)
print("QUICK TEST - 10 SCENARIOS")
print("="*60)

passed = 0
for i, (query, expected_type) in enumerate(tests, 1):
    print(f"\n[{i}/10] {query[:50]}...")
    try:
        start = time.time()
        sid = create_session()
        result = send_message(sid, query)
        elapsed = time.time() - start
        
        if "error" in result:
            print(f"  ❌ ERROR: {result['error'][:100]}")
        else:
            agent = result["agent"]
            content = result["content"][:150]
            
            # Check if routed to expected type
            routed_correct = expected_type.lower() in agent.lower()
            status = "✅" if routed_correct else "⚠️"
            passed += 1 if routed_correct else 0
            
            print(f"  {status} Agent: {agent} ({elapsed:.1f}s)")
            print(f"     Response: {content}...")
            
    except Exception as e:
        print(f"  ❌ EXCEPTION: {e}")

print("\n" + "="*60)
print(f"RESULTS: {passed}/{len(tests)} correctly routed")
print("="*60)
