"""
60 Conversation Test - Simplified version
Tests all specialists with real Bedrock calls
"""
import subprocess
import sys
import time
import os
import asyncio
import aiohttp
import json
from datetime import datetime

BACKEND_DIR = r"d:\ai_Agentic_Multi-Specialist_Customer_Service_System\backend"
PORT = 8001
BASE_URL = f"http://localhost:{PORT}"
API = "/api/v1"

# 60 test conversations (simplified - each specialist gets ~7 conversations)
CONVERSATIONS = [
    # ACCOUNT (7)
    {"specialist": "account", "name": "Password Reset", "turns": ["I need to reset my password", "I have email access", "Got the link, what next?", "Working now, thanks"]},
    {"specialist": "account", "name": "Account Locked", "turns": ["My account is locked", "I forgot security questions", "Can you unlock another way?", "Back in, thanks"]},
    {"specialist": "account", "name": "Update Contact", "turns": ["Need to update my phone", "New number 555-1234", "Also update my address", "123 Main St NY 10001"]},
    {"specialist": "account", "name": "2FA Setup", "turns": ["How to set up 2FA?", "Want to use an app", "What if I lose my phone?", "Backup codes saved"]},
    {"specialist": "account", "name": "Account Upgrade", "turns": ["What are premium benefits?", "How much per month?", "Free trial available?", "Sign me up"]},
    {"specialist": "account", "name": "Notifications", "turns": ["Too many email alerts", "Just keep security alerts", "What about text alerts?", "Turn those off"]},
    {"specialist": "account", "name": "Account Info", "turns": ["When did I open my account?", "What type is it?", "What features included?", "Can I add features?"]},
    
    # BILLING (7)
    {"specialist": "billing", "name": "Dispute Charge", "turns": ["I want to dispute a charge", "Its for 250 dollars", "File the dispute please", "How long for refund?"]},
    {"specialist": "billing", "name": "Payment Plan", "turns": ["Cant pay full balance", "Can I set up a plan?", "What are the terms?", "Set it up please"]},
    {"specialist": "billing", "name": "Late Fee", "turns": ["Why was I charged a late fee?", "I thought I paid on time", "Can you waive it?", "Thanks for the waiver"]},
    {"specialist": "billing", "name": "Statement Help", "turns": ["Need help with my statement", "What is this charge?", "And this one?", "Got it, thanks"]},
    {"specialist": "billing", "name": "Payment Failed", "turns": ["My payment didnt go through", "I used my debit card", "Can I try again?", "Its working now"]},
    {"specialist": "billing", "name": "AutoPay Setup", "turns": ["Set up automatic payments", "Use my checking account", "What day each month?", "The 15th please"]},
    {"specialist": "billing", "name": "Bill History", "turns": ["Show my payment history", "For the last 6 months", "Did I miss any?", "All good then"]},
    
    # TECHNICAL (7)
    {"specialist": "technical", "name": "App Crash", "turns": ["App keeps crashing", "Using iPhone 15", "Already reinstalled", "Any other solution?"]},
    {"specialist": "technical", "name": "Login Issue", "turns": ["Cant log into website", "Password is correct", "Tried different browser", "Cookies cleared too"]},
    {"specialist": "technical", "name": "Transfer Error", "turns": ["Transfer failed with error", "It says insufficient funds", "But I have money", "Please check"]},
    {"specialist": "technical", "name": "App Update", "turns": ["App needs update?", "How do I update?", "Will I lose my data?", "Updating now"]},
    {"specialist": "technical", "name": "Security Alert", "turns": ["Got a strange alert", "It says suspicious activity", "Wasnt me", "Please secure it"]},
    {"specialist": "technical", "name": "Print Statement", "turns": ["Cant print statement", "Using Chrome", "Tried PDF download", "That worked thanks"]},
    {"specialist": "technical", "name": "Mobile Deposit", "turns": ["Mobile deposit not working", "Photo too blurry it says", "Better lighting helped", "Deposit accepted"]},
    
    # LOAN (7)
    {"specialist": "loan", "name": "Personal Loan Rates", "turns": ["What are loan rates?", "For personal loans", "Whats the max amount?", "How to apply?"]},
    {"specialist": "loan", "name": "Home Mortgage", "turns": ["Need mortgage info", "30-year fixed rate?", "Down payment needed?", "Documents required?"]},
    {"specialist": "loan", "name": "Auto Loan", "turns": ["Auto loan available?", "For a new car", "What rate can I get?", "Pre-approval possible?"]},
    {"specialist": "loan", "name": "Refinance", "turns": ["Want to refinance", "Current rate is 7%", "What can I get now?", "Start the process"]},
    {"specialist": "loan", "name": "Pay Off Early", "turns": ["Can I pay off early?", "Any prepayment penalty?", "How to make extra payments?", "Perfect, doing that"]},
    {"specialist": "loan", "name": "Credit Line", "turns": ["Increase credit line?", "Currently have 10k", "What do I need?", "Submit the request"]},
    {"specialist": "loan", "name": "Loan Status", "turns": ["Check my loan status", "Applied last week", "Still processing?", "When will I know?"]},
    
    # CARD (7)
    {"specialist": "card", "name": "Lost Card", "turns": ["I lost my card", "Need a replacement", "How long to arrive?", "Can I use temp number?"]},
    {"specialist": "card", "name": "Rewards Balance", "turns": ["Check rewards balance", "How to redeem?", "For travel please", "Book a flight"]},
    {"specialist": "card", "name": "Credit Limit", "turns": ["Increase credit limit", "Current is 5000", "Need 10000", "What decides it?"]},
    {"specialist": "card", "name": "Foreign Transaction", "turns": ["Traveling abroad", "Will card work?", "Any foreign fees?", "Good to know"]},
    {"specialist": "card", "name": "Authorized User", "turns": ["Add authorized user", "Its my spouse", "What info needed?", "Add them please"]},
    {"specialist": "card", "name": "Card Benefits", "turns": ["What card benefits?", "Travel insurance?", "Purchase protection?", "How to use them?"]},
    {"specialist": "card", "name": "Activate Card", "turns": ["Need to activate card", "Got it in mail", "Where do I call?", "Done, thanks"]},
    
    # INVESTMENT (6)
    {"specialist": "investment", "name": "Open IRA", "turns": ["Open retirement account", "Traditional or Roth?", "What are fees?", "Open Roth please"]},
    {"specialist": "investment", "name": "Portfolio Review", "turns": ["Review my portfolio", "How is it performing?", "Should I rebalance?", "Do it please"]},
    {"specialist": "investment", "name": "Mutual Funds", "turns": ["Show mutual funds", "Low risk options?", "Minimum investment?", "Invest 1000"]},
    {"specialist": "investment", "name": "Dividend Stock", "turns": ["Best dividend stocks?", "What yields?", "How often paid?", "Invest in them"]},
    {"specialist": "investment", "name": "Transfer 401k", "turns": ["Transfer old 401k", "From previous employer", "How long does it take?", "Start the transfer"]},
    {"specialist": "investment", "name": "Tax Questions", "turns": ["Investment tax questions", "Capital gains?", "Tax-loss harvesting?", "Do that for me"]},
    
    # INSURANCE (6)
    {"specialist": "insurance", "name": "Life Quote", "turns": ["Life insurance quote", "For 500k coverage", "Term or whole?", "20-year term please"]},
    {"specialist": "insurance", "name": "Auto Quote", "turns": ["Auto insurance quote", "2023 Honda Accord", "Full coverage", "What does it cost?"]},
    {"specialist": "insurance", "name": "Home Insurance", "turns": ["Home insurance options", "House worth 300k", "Flood coverage?", "Add flood please"]},
    {"specialist": "insurance", "name": "File Claim", "turns": ["Need to file claim", "Car accident", "Other driver at fault", "Submit the claim"]},
    {"specialist": "insurance", "name": "Policy Change", "turns": ["Change policy", "Add a driver", "My teenager", "What increases?"]},
    {"specialist": "insurance", "name": "Cancel Policy", "turns": ["Cancel auto policy", "Got better rate elsewhere", "Any penalties?", "Proceed with cancel"]},
    
    # SECURITY (6)
    {"specialist": "security", "name": "Suspicious Login", "turns": ["Suspicious login alert", "Wasnt me who logged in", "From where?", "Secure my account"]},
    {"specialist": "security", "name": "Change Password", "turns": ["Need to change password", "Make it stronger", "Two-factor too?", "Set it all up"]},
    {"specialist": "security", "name": "Phishing Email", "turns": ["Got phishing email", "Looked like from you", "Didnt click anything", "What should I do?"]},
    {"specialist": "security", "name": "Account Recovery", "turns": ["Need account recovery", "Forgot everything", "Have my ID", "Verify me please"]},
    {"specialist": "security", "name": "Freeze Credit", "turns": ["Freeze my credit", "Identity theft concern", "At all bureaus?", "Do all of them"]},
    {"specialist": "security", "name": "Security Review", "turns": ["Security settings review", "All up to date?", "Any recommendations?", "Implement them"]},
    
    # FRAUD (7)
    {"specialist": "fraud", "name": "Fraud Alert", "turns": ["Unauthorized transaction", "I didnt make it", "For 500 dollars", "Dispute it please"]},
    {"specialist": "fraud", "name": "Card Stolen", "turns": ["Card was stolen", "Cancel it now", "Any charges made?", "Dispute all of them"]},
    {"specialist": "fraud", "name": "Identity Theft", "turns": ["Think identity stolen", "Strange accounts appearing", "What do I do?", "Help me secure everything"]},
    {"specialist": "fraud", "name": "Scam Call", "turns": ["Got scam call", "They had my info", "Didnt give more", "Should I worry?"]},
    {"specialist": "fraud", "name": "ATM Skimmer", "turns": ["Think I used skimmed ATM", "Card was stuck briefly", "What should I do?", "New card please"]},
    {"specialist": "fraud", "name": "Check Fraud", "turns": ["Someone forged my check", "Cashed it for 2000", "I have proof", "Investigate please"]},
    {"specialist": "fraud", "name": "Account Takeover", "turns": ["Someone accessed my account", "Changed my email", "Transferred money out", "Help me now please"]},
]


def start_server():
    """Start the uvicorn server"""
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
    while time.time() - start < 60:
        line = process.stdout.readline()
        if "ready to serve" in line.lower() or "uvicorn running" in line.lower():
            time.sleep(3)
            return process
    return process


async def run_conversation(session, conv, conv_num):
    """Run a single conversation"""
    result = {
        "num": conv_num,
        "specialist": conv["specialist"],
        "name": conv["name"],
        "success": True,
        "turns": [],
        "total_time": 0
    }
    
    start = time.time()
    
    # Create session
    try:
        async with session.post(
            f"{BASE_URL}{API}/sessions/start",
            json={"user_id": f"user_{conv_num}", "user_name": f"User {conv_num}", "channel": "web"}
        ) as response:
            if response.status != 200:
                result["success"] = False
                result["error"] = f"Session failed: {response.status}"
                return result
            data = await response.json()
            sid = data["session_id"]
    except Exception as e:
        result["success"] = False
        result["error"] = f"Session error: {e}"
        return result
    
    # Run turns
    for i, msg in enumerate(conv["turns"], 1):
        turn_start = time.time()
        try:
            async with session.post(
                f"{BASE_URL}{API}/sessions/{sid}/message",
                json={"text": msg},
                timeout=aiohttp.ClientTimeout(total=120)
            ) as response:
                duration = round(time.time() - turn_start, 1)
                
                if response.status != 200:
                    result["turns"].append({"turn": i, "success": False, "error": f"HTTP {response.status}", "duration": duration})
                    result["success"] = False
                else:
                    data = await response.json()
                    result["turns"].append({
                        "turn": i, 
                        "success": True, 
                        "agent": data.get("agent_name", "?"),
                        "duration": duration
                    })
        except asyncio.TimeoutError:
            result["turns"].append({"turn": i, "success": False, "error": "timeout", "duration": 120})
            result["success"] = False
        except Exception as e:
            result["turns"].append({"turn": i, "success": False, "error": str(e)})
            result["success"] = False
    
    result["total_time"] = round(time.time() - start, 1)
    return result


async def run_all():
    """Run all conversations"""
    results = []
    
    async with aiohttp.ClientSession() as session:
        # Health check
        try:
            async with session.get(f"{BASE_URL}/health") as response:
                if response.status != 200:
                    print(f"[FAIL] Backend not healthy")
                    return results
                print("[OK] Backend healthy")
        except Exception as e:
            print(f"[FAIL] Cannot connect: {e}")
            return results
        
        # Run conversations
        for i, conv in enumerate(CONVERSATIONS, 1):
            print(f"\n[{i:2d}/{len(CONVERSATIONS)}] {conv['specialist']}: {conv['name']}", end="", flush=True)
            
            result = await run_conversation(session, conv, i)
            results.append(result)
            
            if result["success"]:
                agents = set(t.get("agent", "?") for t in result["turns"] if t.get("success"))
                print(f" - PASS ({result['total_time']}s) [{', '.join(agents)}]")
            else:
                print(f" - FAIL")
            
            await asyncio.sleep(0.2)
    
    return results


def main():
    print("=" * 70)
    print("60 CONVERSATION TEST WITH REAL BEDROCK CALLS")
    print("=" * 70)
    
    print("\nStarting server...")
    server = start_server()
    time.sleep(3)
    
    try:
        results = asyncio.run(run_all())
        
        if not results:
            print("\n[FAIL] No results")
            return
        
        # Summary
        print("\n" + "=" * 70)
        print("SUMMARY")
        print("=" * 70)
        
        passed = sum(1 for r in results if r["success"])
        failed = len(results) - passed
        total_time = sum(r.get("total_time", 0) for r in results)
        
        print(f"Conversations: {len(results)}")
        print(f"Passed: {passed}")
        print(f"Failed: {failed}")
        print(f"Success Rate: {passed/len(results)*100:.1f}%")
        print(f"Total Time: {total_time:.1f}s")
        print(f"Avg per Conversation: {total_time/len(results):.1f}s")
        
        # By specialist
        print("\nBy Specialist:")
        specialists = {}
        for r in results:
            s = r["specialist"]
            if s not in specialists:
                specialists[s] = {"passed": 0, "total": 0, "time": 0}
            specialists[s]["total"] += 1
            specialists[s]["time"] += r.get("total_time", 0)
            if r["success"]:
                specialists[s]["passed"] += 1
        
        for s, data in specialists.items():
            avg = data["time"] / max(data["total"], 1)
            print(f"  {s}: {data['passed']}/{data['total']} passed, {avg:.1f}s avg")
        
        # Show failures
        if failed > 0:
            print("\nFailed:")
            for r in results:
                if not r["success"]:
                    print(f"  [{r['num']}] {r['specialist']}/{r['name']}: {r.get('error', 'turn failure')}")
        
        # Save
        report = f"test_60_results_{datetime.now().strftime('%Y%m%d_%H%M%S')}.json"
        with open(os.path.join(BACKEND_DIR, report), "w") as f:
            json.dump(results, f, indent=2)
        print(f"\nResults saved to: {report}")
        
    except KeyboardInterrupt:
        print("\n\nInterrupted")
    except Exception as e:
        print(f"\n[ERROR] {e}")
        import traceback
        traceback.print_exc()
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
