"""
Extended test - 20 conversations with 4 turns each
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

# Test conversations - 20 total with 4 turns each = 80 messages
CONVERSATIONS = [
    # LOAN (3 conversations)
    {
        "name": "Personal Loan Rates",
        "expected": "loan",
        "messages": [
            "What are your personal loan rates?",
            "What credit score do I need for the best rate?",
            "What's the maximum I can borrow?",
            "How do I apply?"
        ]
    },
    {
        "name": "Auto Loan",
        "expected": "loan",
        "messages": [
            "I want to finance a new car",
            "What are your auto loan rates?",
            "Can I get pre-approved?",
            "How long is pre-approval valid?"
        ]
    },
    {
        "name": "Loan Payment Calculation",
        "expected": "loan",
        "messages": [
            "What would monthly payments be on a $25,000 loan?",
            "For 48 months",
            "What about 60 months?",
            "What's the total interest difference?"
        ]
    },
    # ACCOUNT (2 conversations)
    {
        "name": "Password Reset",
        "expected": "account",
        "messages": [
            "I need to reset my password",
            "Yes I have access to my email",
            "Got the reset link",
            "It's working now thanks"
        ]
    },
    {
        "name": "Update Contact Info",
        "expected": "account",
        "messages": [
            "I need to update my phone number",
            "My new number is 555-123-4567",
            "Also update my email",
            "newemail@example.com"
        ]
    },
    # BILLING (2 conversations)
    {
        "name": "Charge Dispute",
        "expected": "billing",
        "messages": [
            "I want to dispute a charge",
            "Show me my recent transactions",
            "Dispute the unknown merchant charge",
            "How long until I get a refund?"
        ]
    },
    {
        "name": "Fee Explanation",
        "expected": "billing",
        "messages": [
            "Why was I charged a late fee?",
            "My payment was only one day late",
            "Can you waive it this one time?",
            "Thank you!"
        ]
    },
    # FRAUD (2 conversations)
    {
        "name": "Suspicious Transaction",
        "expected": "fraud",
        "messages": [
            "There's a transaction I don't recognize",
            "It's from a store in a state I've never been to",
            "I've had my card with me the whole time",
            "Block my account and investigate"
        ]
    },
    {
        "name": "Phishing Report",
        "expected": "fraud",
        "messages": [
            "I think I fell for a phishing email",
            "I clicked a link and entered my password",
            "What should I do now?",
            "I've changed my password"
        ]
    },
    # CREDIT CARD (2 conversations)
    {
        "name": "Lost Card",
        "expected": "credit_card",
        "messages": [
            "I lost my credit card",
            "I think I left it at a restaurant",
            "Cancel it and send a new one",
            "How long until the new one arrives?"
        ]
    },
    {
        "name": "Rewards Points",
        "expected": "credit_card",
        "messages": [
            "How many reward points do I have?",
            "What can I redeem them for?",
            "How much cash back is that?",
            "Redeem $50 as a statement credit"
        ]
    },
    # TECHNICAL (2 conversations)
    {
        "name": "Mobile App Issue",
        "expected": "technical",
        "messages": [
            "The mobile app keeps crashing",
            "I'm on Android 14",
            "I've already cleared the cache",
            "Reinstalling fixed it, thanks"
        ]
    },
    {
        "name": "Website Error",
        "expected": "technical",
        "messages": [
            "I keep getting error 503 on your website",
            "It's been happening for an hour",
            "I need to pay my bill",
            "Is there another way to pay?"
        ]
    },
    # INSURANCE (2 conversations)
    {
        "name": "Auto Insurance Quote",
        "expected": "insurance",
        "messages": [
            "I need a quote for auto insurance",
            "2024 Toyota Camry, clean driving record",
            "I want comprehensive coverage",
            "How do I sign up?"
        ]
    },
    {
        "name": "Insurance Claim",
        "expected": "insurance",
        "messages": [
            "I need to file an insurance claim",
            "My car was damaged in a parking lot",
            "I have photos of the damage",
            "What are the next steps?"
        ]
    },
    # INVESTMENT (2 conversations)
    {
        "name": "Portfolio Review",
        "expected": "investment",
        "messages": [
            "Can you check my portfolio performance?",
            "It seems like it's underperforming",
            "What changes do you recommend?",
            "Go ahead and rebalance it"
        ]
    },
    {
        "name": "IRA Contribution",
        "expected": "investment",
        "messages": [
            "I want to contribute to my IRA",
            "What's the maximum I can contribute?",
            "I'll do the full amount",
            "Transfer from my checking account"
        ]
    },
    # COMPLAINTS (2 conversations)
    {
        "name": "Long Wait Time",
        "expected": "complaints",
        "messages": [
            "I've been on hold for 2 hours, this is ridiculous!",
            "I just needed to check my balance",
            "This is unacceptable service",
            "I want to speak to a manager"
        ]
    },
    {
        "name": "Unresolved Issue",
        "expected": "complaints",
        "messages": [
            "I've called 5 times about the same problem",
            "My account balance is still wrong",
            "Nobody seems able to fix it",
            "I need this resolved today"
        ]
    },
    # TRANSACTION (1 conversation)
    {
        "name": "Recent Transactions",
        "expected": "transaction",
        "messages": [
            "Show me my recent transactions",
            "What was my last purchase?",
            "How much did I spend this week?",
            "Download a statement"
        ]
    }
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
    
    start = time.time()
    while time.time() - start < 30:
        line = process.stdout.readline()
        if "uvicorn running" in line.lower():
            return process
        if process.poll() is not None:
            return None
    return process  # Return anyway, might be ready


def run_conversation(conv, conv_num, total):
    name = conv["name"]
    expected = conv["expected"]
    messages = conv["messages"]
    
    print(f"\n[{conv_num}/{total}] {name}")
    print(f"  Expected agent: {expected}")
    
    try:
        # Create session
        r = requests.post(
            f"{BASE_URL}{API}/sessions/start",
            json={"user_id": f"test-{conv_num}-{int(time.time())}", "user_name": "Test", "channel": "web"},
            timeout=10
        )
        session_id = r.json()["session_id"]
        
        results = []
        for i, msg in enumerate(messages, 1):
            start = time.time()
            r = requests.post(
                f"{BASE_URL}{API}/sessions/{session_id}/message",
                json={"text": msg},
                timeout=180
            )
            elapsed = time.time() - start
            
            if r.status_code == 200:
                data = r.json()
                agent = data.get("agent_name", "unknown")
                content = data.get("content", "")[:150]
                print(f"  Turn {i}: {agent} ({elapsed:.1f}s)")
                print(f"    Q: {msg[:50]}...")
                print(f"    A: {content}...")
                results.append({"agent": agent, "success": True})
            else:
                print(f"  Turn {i}: ERROR - {r.text[:100]}")
                results.append({"success": False})
        
        # Check if first turn went to correct agent
        first_agent = results[0].get("agent", "").lower() if results else ""
        correct_routing = expected.lower() in first_agent
        
        status = "PASS" if correct_routing else "MISMATCH"
        print(f"  Result: {status}")
        return {"name": name, "expected": expected, "success": correct_routing, "turns": len([r for r in results if r.get("success")])}
        
    except Exception as e:
        print(f"  ERROR: {e}")
        return {"name": name, "expected": expected, "success": False, "turns": 0, "error": str(e)}


def main():
    print("="*70)
    print("MULTI-SPECIALIST TEST - 20 CONVERSATIONS x 4 TURNS = 80 MESSAGES")
    print("="*70)
    
    # Start server
    print("\nStarting server...")
    server = start_server()
    if not server:
        print("Failed to start server!")
        return
    
    # Wait for ready
    time.sleep(5)
    
    try:
        # Verify server
        try:
            r = requests.get(f"{BASE_URL}/health", timeout=5)
            print(f"Server health: {r.json()['status']}")
        except:
            print("Server not responding!")
            return
        
        # Run tests
        results = []
        total = len(CONVERSATIONS)
        
        for i, conv in enumerate(CONVERSATIONS, 1):
            result = run_conversation(conv, i, total)
            results.append(result)
            time.sleep(0.5)  # Brief pause between conversations
        
        # Summary
        print("\n" + "="*70)
        print("TEST SUMMARY")
        print("="*70)
        
        correct = sum(1 for r in results if r["success"])
        total_turns = sum(r["turns"] for r in results)
        
        print(f"Correct routing: {correct}/{total} ({100*correct/total:.0f}%)")
        print(f"Successful turns: {total_turns}/{total*4}")
        
        # Group by specialist
        print("\nBy specialist:")
        by_specialist = {}
        for r in results:
            spec = r["expected"]
            if spec not in by_specialist:
                by_specialist[spec] = {"total": 0, "correct": 0}
            by_specialist[spec]["total"] += 1
            by_specialist[spec]["correct"] += 1 if r["success"] else 0
        
        for spec, data in sorted(by_specialist.items()):
            print(f"  {spec}: {data['correct']}/{data['total']}")
        
        # Show mismatches
        mismatches = [r for r in results if not r["success"]]
        if mismatches:
            print("\nMismatched routings:")
            for r in mismatches:
                print(f"  - {r['name']}: expected {r['expected']}")
        
        # Save results
        with open("test_results.json", "w") as f:
            json.dump(results, f, indent=2)
        print("\nResults saved to test_results.json")
        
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
