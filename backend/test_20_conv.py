"""
20 Conversation Test with 4 Turns Each
Tests various specialist areas sequentially
"""
import subprocess
import sys
import time
import requests
import os
import json

BACKEND_DIR = r"d:\ai_Agentic_Multi-Specialist_Customer_Service_System\backend"
PORT = 8001
BASE_URL = f"http://localhost:{PORT}"
API = "/api/v1"

# 20 diverse conversations covering all specialists
CONVERSATIONS = [
    {
        "name": "Personal Loan Inquiry",
        "expected_agent": "Loan",
        "messages": [
            "What are your personal loan rates?",
            "What's the maximum amount I can borrow?",
            "How long does approval take?",
            "Can I apply online?"
        ]
    },
    {
        "name": "Billing Dispute",
        "expected_agent": "Billing",
        "messages": [
            "I see a charge I don't recognize on my statement",
            "It's for $47.99 from XYZ Corp",
            "I definitely didn't make this purchase",
            "Please dispute it for me"
        ]
    },
    {
        "name": "Mobile App Issue",
        "expected_agent": "Technical",
        "messages": [
            "Your mobile banking app won't load",
            "I'm using an iPhone 15",
            "I've already tried reinstalling",
            "Is there an alternative way to check my balance?"
        ]
    },
    {
        "name": "Account Update",
        "expected_agent": "Account",
        "messages": [
            "I need to update my mailing address",
            "My new address is 123 Main St, New York NY 10001",
            "Also update my phone number",
            "Can you confirm the changes?"
        ]
    },
    {
        "name": "Credit Card Question",
        "expected_agent": "Card",
        "messages": [
            "I want to know my credit card rewards balance",
            "How do I redeem points for travel?",
            "What's the points-to-dollars conversion?",
            "Can I transfer points to airlines?"
        ]
    },
    {
        "name": "Investment Inquiry",
        "expected_agent": "Investment",
        "messages": [
            "I want to learn about investment options",
            "What mutual funds do you offer?",
            "What are the fees?",
            "How do I open an investment account?"
        ]
    },
    {
        "name": "Insurance Question",
        "expected_agent": "Insurance",
        "messages": [
            "Tell me about your life insurance products",
            "What coverage amounts are available?",
            "Do you offer term and whole life?",
            "How do premiums work?"
        ]
    },
    {
        "name": "Security Concern",
        "expected_agent": "Security",
        "messages": [
            "I think someone tried to access my account",
            "I got a notification about a login attempt",
            "It wasn't me who tried to log in",
            "Please secure my account"
        ]
    },
    {
        "name": "General Service",
        "expected_agent": "Account",
        "messages": [
            "What banking services do you offer?",
            "Do you have branches near me?",
            "What are your hours?",
            "Can I open an account online?"
        ]
    },
    {
        "name": "Home Loan",
        "expected_agent": "Loan",
        "messages": [
            "I'm interested in a mortgage",
            "What's your current 30-year fixed rate?",
            "How much down payment is needed?",
            "What documents do I need to apply?"
        ]
    },
    {
        "name": "Bill Payment Issue",
        "expected_agent": "Billing",
        "messages": [
            "My automatic payment didn't go through",
            "It was supposed to pay my credit card",
            "Is there a late fee now?",
            "Can you waive the fee?"
        ]
    },
    {
        "name": "Online Banking Help",
        "expected_agent": "Technical",
        "messages": [
            "I can't log into online banking",
            "It says my password is wrong",
            "I haven't changed my password",
            "Can you help me reset it?"
        ]
    },
    {
        "name": "Wire Transfer",
        "expected_agent": "Account",
        "messages": [
            "I need to send a wire transfer",
            "It's going to an international account",
            "What information do I need?",
            "How long will it take?"
        ]
    },
    {
        "name": "Lost Card",
        "expected_agent": "Card",
        "messages": [
            "I lost my debit card",
            "I'm not sure if someone used it",
            "Can you check for suspicious activity?",
            "Please send a replacement"
        ]
    },
    {
        "name": "Retirement Planning",
        "expected_agent": "Investment",
        "messages": [
            "I want to open a retirement account",
            "What's the difference between IRA types?",
            "How much can I contribute annually?",
            "Do you offer Roth IRAs?"
        ]
    },
    {
        "name": "Auto Insurance",
        "expected_agent": "Insurance",
        "messages": [
            "I need a quote for car insurance",
            "I have a 2023 Honda Accord",
            "What coverage options do you have?",
            "Do you offer accident forgiveness?"
        ]
    },
    {
        "name": "Fraud Alert",
        "expected_agent": "Security",
        "messages": [
            "I received a suspicious email claiming to be from you",
            "It asked for my account information",
            "I didn't click any links",
            "Is this a phishing attempt?"
        ]
    },
    {
        "name": "Small Business Loan",
        "expected_agent": "Loan",
        "messages": [
            "I need a loan for my small business",
            "What are your business loan rates?",
            "What collateral is required?",
            "How quickly can I get approved?"
        ]
    },
    {
        "name": "Fee Explanation",
        "expected_agent": "Billing",
        "messages": [
            "Why was I charged a maintenance fee?",
            "I thought my account was fee-free",
            "What are the requirements to avoid fees?",
            "Can you refund this fee?"
        ]
    },
    {
        "name": "App Notification Settings",
        "expected_agent": "Technical",
        "messages": [
            "How do I turn on transaction alerts?",
            "I want push notifications for purchases",
            "Can I set a threshold amount?",
            "Will I get email alerts too?"
        ]
    },
]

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


def run_conversation(conv_num, conv):
    """Run a single conversation and return results"""
    name = conv["name"]
    messages = conv["messages"]
    expected = conv.get("expected_agent", "")
    
    results = {
        "name": name,
        "success": True,
        "turns": [],
        "errors": []
    }
    
    # Create session
    try:
        r = requests.post(f"{BASE_URL}{API}/sessions/start", 
            json={"user_id": f"user{conv_num}", "user_name": f"User {conv_num}", "channel": "web"}, 
            timeout=30)
        if r.status_code != 200:
            results["success"] = False
            results["errors"].append(f"Session creation failed: {r.status_code}")
            return results
        
        sid = r.json()["session_id"]
    except Exception as e:
        results["success"] = False
        results["errors"].append(f"Session creation error: {e}")
        return results
    
    # Run each turn
    for i, msg in enumerate(messages, 1):
        try:
            start = time.time()
            r = requests.post(f"{BASE_URL}{API}/sessions/{sid}/message",
                json={"text": msg}, timeout=120)
            duration = time.time() - start
            
            if r.status_code != 200:
                results["success"] = False
                results["errors"].append(f"Turn {i} failed: {r.status_code}")
                results["turns"].append({
                    "turn": i,
                    "success": False,
                    "duration": duration
                })
            else:
                data = r.json()
                agent = data.get("agent_name", "Unknown")
                response = data.get("content", "")[:100]
                
                results["turns"].append({
                    "turn": i,
                    "success": True,
                    "agent": agent,
                    "duration": duration,
                    "response_preview": response
                })
                
        except requests.exceptions.Timeout:
            results["success"] = False
            results["errors"].append(f"Turn {i} timeout")
            results["turns"].append({
                "turn": i,
                "success": False,
                "duration": 120,
                "error": "timeout"
            })
        except Exception as e:
            results["success"] = False
            results["errors"].append(f"Turn {i} error: {e}")
            results["turns"].append({
                "turn": i,
                "success": False,
                "error": str(e)
            })
    
    return results


def main():
    print("=" * 70)
    print("20 CONVERSATION TEST (4 turns each)")
    print("=" * 70)
    
    print("\nStarting server...")
    server = start_server()
    time.sleep(3)
    
    all_results = []
    passed = 0
    failed = 0
    total_time = 0
    
    try:
        for i, conv in enumerate(CONVERSATIONS, 1):
            print(f"\n[{i:2d}/{len(CONVERSATIONS)}] {conv['name']}", end="", flush=True)
            start = time.time()
            result = run_conversation(i, conv)
            duration = time.time() - start
            total_time += duration
            
            if result["success"]:
                passed += 1
                agents = [t.get("agent", "?") for t in result["turns"] if t.get("success")]
                print(f" - PASS ({duration:.1f}s) [{', '.join(set(agents))}]")
            else:
                failed += 1
                print(f" - FAIL ({duration:.1f}s)")
                for err in result["errors"]:
                    print(f"    Error: {err}")
            
            all_results.append(result)
        
        print("\n" + "=" * 70)
        print(f"FINAL RESULTS: {passed}/{len(CONVERSATIONS)} passed, {failed} failed")
        print(f"Total time: {total_time:.1f}s")
        print(f"Average per conversation: {total_time/len(CONVERSATIONS):.1f}s")
        print("=" * 70)
        
        # Show failed conversations
        if failed > 0:
            print("\nFailed conversations:")
            for r in all_results:
                if not r["success"]:
                    print(f"  - {r['name']}: {r['errors']}")
        
    except KeyboardInterrupt:
        print("\n\nInterrupted by user")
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
