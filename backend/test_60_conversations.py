"""
Comprehensive 60-Conversation Test Suite
Tests all 9 specialist agents with 4-turn conversations each
Uses real AWS Bedrock calls for authentic responses
"""

import asyncio
import aiohttp
import json
import time
from typing import List, Dict, Any
from datetime import datetime

BASE_URL = "http://localhost:8001"
API_PREFIX = "/api/v1"

# Test conversations organized by specialist type
TEST_SCENARIOS = {
    # ==================== ACCOUNT SPECIALIST (7 conversations) ====================
    "account": [
        {
            "name": "Password Reset Flow",
            "turns": [
                "I need to reset my password",
                "Yes I have access to my email",
                "Okay I got the reset link, now what?",
                "Thanks it's working now"
            ]
        },
        {
            "name": "Account Locked",
            "turns": [
                "My account is locked and I can't log in",
                "I don't remember my security questions",
                "Can you unlock it another way?",
                "Great, I'm back in. How can I prevent this?"
            ]
        },
        {
            "name": "Update Contact Info",
            "turns": [
                "I need to update my phone number on file",
                "My new number is 555-123-4567",
                "Also change my mailing address",
                "123 Main Street, Suite 4, New York NY 10001"
            ]
        },
        {
            "name": "Two-Factor Setup",
            "turns": [
                "How do I set up two-factor authentication?",
                "I want to use an authenticator app",
                "What happens if I lose my phone?",
                "Got it, backup codes saved. Thanks!"
            ]
        },
        {
            "name": "Account Upgrade",
            "turns": [
                "What are the benefits of a premium account?",
                "How much does it cost per month?",
                "Can I try it free first?",
                "Sign me up for the trial please"
            ]
        },
        {
            "name": "Notification Preferences",
            "turns": [
                "I'm getting too many email notifications",
                "Just keep security alerts on",
                "What about text message alerts?",
                "Turn those off completely"
            ]
        },
        {
            "name": "Account Closure Inquiry",
            "turns": [
                "I'm thinking about closing my account",
                "What happens to my data?",
                "How long do you keep records after closure?",
                "I'll think about it, don't close it yet"
            ]
        }
    ],
    
    # ==================== BILLING SPECIALIST (7 conversations) ====================
    "billing": [
        {
            "name": "Dispute Recent Charge",
            "turns": [
                "I want to dispute a charge from last week",
                "It was around $250 that I don't recognize",
                "Yes please file the dispute",
                "How long until I get my money back?"
            ]
        },
        {
            "name": "Payment Plan Request",
            "turns": [
                "I can't pay my full balance this month",
                "Can I set up a payment plan?",
                "What are my options for a $500 balance?",
                "Set up the 3-month plan please"
            ]
        },
        {
            "name": "Fee Explanation",
            "turns": [
                "Why was I charged a late fee?",
                "My payment was only one day late",
                "Can you waive it this time?",
                "Thank you so much!"
            ]
        },
        {
            "name": "Statement Request",
            "turns": [
                "Can I get a copy of last month's statement?",
                "I need it for tax purposes",
                "Can you email it as a PDF?",
                "Also send December's statement"
            ]
        },
        {
            "name": "Autopay Setup",
            "turns": [
                "I want to set up automatic payments",
                "Use my checking account ending in 4567",
                "Pay the minimum due each month",
                "What day will it process?"
            ]
        },
        {
            "name": "Refund Status",
            "turns": [
                "I was told I'd get a refund two weeks ago",
                "It was for a returned item, about $75",
                "When should I expect it?",
                "Can you expedite it?"
            ]
        },
        {
            "name": "Multiple Charges Investigation",
            "turns": [
                "I see duplicate charges on my account",
                "Netflix charged me twice this month",
                "Yes I only have one subscription",
                "Please refund the duplicate"
            ]
        }
    ],
    
    # ==================== LOAN SPECIALIST (7 conversations) ====================
    "loan": [
        {
            "name": "Personal Loan Rates",
            "turns": [
                "What's the APR on your personal loans?",
                "What credit score do I need for the best rate?",
                "What loan amounts are available?",
                "How do I apply?"
            ]
        },
        {
            "name": "Loan Application Status",
            "turns": [
                "I applied for a loan last week, any update?",
                "My application ID is APP-2024-001",
                "What else do you need from me?",
                "When will I know if I'm approved?"
            ]
        },
        {
            "name": "Auto Loan Inquiry",
            "turns": [
                "I'm looking to finance a new car",
                "What are your auto loan rates?",
                "Can I get pre-approved?",
                "How long is the pre-approval valid?"
            ]
        },
        {
            "name": "Refinancing Options",
            "turns": [
                "Can I refinance my existing loan?",
                "My current rate is 8.5%",
                "What rate could I get now?",
                "Start the refinancing process please"
            ]
        },
        {
            "name": "Payment Calculation",
            "turns": [
                "What would my monthly payment be on a $20,000 loan?",
                "For 48 months",
                "What about 60 months?",
                "What's the total interest difference?"
            ]
        },
        {
            "name": "Early Payoff",
            "turns": [
                "Can I pay off my loan early?",
                "Are there any prepayment penalties?",
                "What's my current payoff amount?",
                "How do I submit the final payment?"
            ]
        },
        {
            "name": "Student Loan Info",
            "turns": [
                "Do you offer student loans?",
                "What are the rates for graduate students?",
                "Can I defer payments while in school?",
                "What documents do I need?"
            ]
        }
    ],
    
    # ==================== INSURANCE SPECIALIST (6 conversations) ====================
    "insurance": [
        {
            "name": "Quote Request",
            "turns": [
                "I need a quote for auto insurance",
                "2023 Honda Accord, clean driving record",
                "I want comprehensive coverage",
                "That sounds good, how do I sign up?"
            ]
        },
        {
            "name": "File a Claim",
            "turns": [
                "I need to file an insurance claim",
                "My car was damaged in a parking lot yesterday",
                "I have photos of the damage",
                "What's the next step in the process?"
            ]
        },
        {
            "name": "Coverage Question",
            "turns": [
                "Does my policy cover rental cars?",
                "What about when traveling internationally?",
                "Can I add rental coverage?",
                "Add it to my policy please"
            ]
        },
        {
            "name": "Premium Reduction",
            "turns": [
                "My premium went up, why?",
                "I haven't had any accidents or tickets",
                "What discounts am I eligible for?",
                "Apply the safe driver discount"
            ]
        },
        {
            "name": "Policy Cancellation",
            "turns": [
                "I want to cancel my policy",
                "I'm switching to another provider",
                "Will I get a refund for the unused period?",
                "When is the effective cancellation date?"
            ]
        },
        {
            "name": "Add Driver",
            "turns": [
                "I need to add my daughter to my policy",
                "She just got her license, she's 17",
                "How much will that increase my premium?",
                "Any discounts for good students?"
            ]
        }
    ],
    
    # ==================== CREDIT CARD SPECIALIST (7 conversations) ====================
    "credit_card": [
        {
            "name": "Lost Card Report",
            "turns": [
                "I lost my credit card",
                "I think I lost it at the grocery store",
                "Please cancel it and send a replacement",
                "How long until the new one arrives?"
            ]
        },
        {
            "name": "Credit Limit Increase",
            "turns": [
                "I'd like to request a credit limit increase",
                "My income has increased since I opened the card",
                "I make $85,000 now",
                "When will I know if it's approved?"
            ]
        },
        {
            "name": "Rewards Inquiry",
            "turns": [
                "How many rewards points do I have?",
                "What can I redeem them for?",
                "How much cash back is that worth?",
                "Redeem $50 as a statement credit"
            ]
        },
        {
            "name": "Suspicious Activity",
            "turns": [
                "I got an alert about suspicious activity",
                "There's a charge from overseas I didn't make",
                "Yes, I've had the card with me the whole time",
                "Block the card and dispute those charges"
            ]
        },
        {
            "name": "Interest Rate Discussion",
            "turns": [
                "What's my current interest rate?",
                "That seems high, can you lower it?",
                "I've been a customer for 5 years",
                "I'll take the 2% reduction, thanks"
            ]
        },
        {
            "name": "Card Upgrade",
            "turns": [
                "What's the difference between silver and gold cards?",
                "Is there an annual fee for gold?",
                "Are the extra benefits worth the fee?",
                "Upgrade me to gold please"
            ]
        },
        {
            "name": "Travel Notification",
            "turns": [
                "I'm traveling to Europe next month",
                "I'll be in France and Italy for two weeks",
                "Will my card work there?",
                "Are there any foreign transaction fees?"
            ]
        }
    ],
    
    # ==================== INVESTMENT SPECIALIST (7 conversations) ====================
    "investment": [
        {
            "name": "Portfolio Review",
            "turns": [
                "Can you review my investment portfolio?",
                "It seems like it's underperforming",
                "What changes do you recommend?",
                "Go ahead and rebalance it"
            ]
        },
        {
            "name": "IRA Contribution",
            "turns": [
                "I want to contribute to my IRA",
                "What's the maximum I can contribute this year?",
                "I'll do the full $7,000",
                "Transfer from my checking account"
            ]
        },
        {
            "name": "Stock Purchase",
            "turns": [
                "I want to buy some stocks",
                "I'm interested in tech companies",
                "What are the trading fees?",
                "Place an order for 10 shares of Apple"
            ]
        },
        {
            "name": "Retirement Planning",
            "turns": [
                "Am I on track for retirement?",
                "I'm 45 and want to retire at 65",
                "I currently have $350,000 saved",
                "How much more should I be saving monthly?"
            ]
        },
        {
            "name": "Dividend Inquiry",
            "turns": [
                "When do I get my dividend payments?",
                "Are they automatically reinvested?",
                "Can I change that to cash payout?",
                "Make the change effective immediately"
            ]
        },
        {
            "name": "Risk Assessment",
            "turns": [
                "I think my investments are too risky",
                "I can't sleep when the market drops",
                "What's a more conservative option?",
                "Move 30% to bonds"
            ]
        },
        {
            "name": "Account Transfer",
            "turns": [
                "I want to transfer an IRA from another bank",
                "It's with Fidelity, about $50,000",
                "What do I need to do?",
                "Send me the transfer form"
            ]
        }
    ],
    
    # ==================== TECHNICAL SPECIALIST (7 conversations) ====================
    "technical": [
        {
            "name": "App Not Loading",
            "turns": [
                "The mobile app won't load",
                "I'm on iPhone, latest iOS",
                "I already tried restarting",
                "Reinstalling worked, thanks!"
            ]
        },
        {
            "name": "Website Error",
            "turns": [
                "I keep getting error 503 on your website",
                "It's been happening for an hour",
                "I need to pay my bill urgently",
                "Is there another way to pay?"
            ]
        },
        {
            "name": "Account Link Issue",
            "turns": [
                "I can't link my external bank account",
                "It keeps saying verification failed",
                "My account and routing numbers are correct",
                "Try the micro-deposit option"
            ]
        },
        {
            "name": "Transaction History Not Loading",
            "turns": [
                "My transaction history won't display",
                "Just shows a blank page",
                "Using Chrome on Windows",
                "Clearing cache fixed it, thanks!"
            ]
        },
        {
            "name": "Bill Pay Issues",
            "turns": [
                "Bill pay isn't working for me",
                "The payment didn't go through",
                "I have sufficient funds",
                "Schedule it for tomorrow instead"
            ]
        },
        {
            "name": "Mobile Check Deposit",
            "turns": [
                "The check deposit feature isn't accepting my check",
                "Says image is unclear but looks fine to me",
                "The check is for $500",
                "I'll try better lighting and a dark background"
            ]
        },
        {
            "name": "Browser Compatibility",
            "turns": [
                "Some features don't work in Safari",
                "The transfer button is grayed out",
                "Is Safari not supported?",
                "I'll use Chrome instead"
            ]
        }
    ],
    
    # ==================== COMPLAINTS SPECIALIST (6 conversations) ====================
    "complaints": [
        {
            "name": "Poor Customer Service",
            "turns": [
                "I had a terrible experience with your support team",
                "I was on hold for 2 hours yesterday",
                "Then the agent couldn't help me at all",
                "I want a supervisor to call me back"
            ]
        },
        {
            "name": "Unresolved Issue Escalation",
            "turns": [
                "I've called 5 times about the same issue",
                "Nobody seems to be able to fix it",
                "My account balance is wrong by $500",
                "I need this resolved TODAY"
            ]
        },
        {
            "name": "Fee Dispute",
            "turns": [
                "I'm furious about these fees",
                "I was never told about the new fee structure",
                "This is unacceptable",
                "Refund all the fees from the past 3 months"
            ]
        },
        {
            "name": "Service Quality Decline",
            "turns": [
                "Your service quality has really gone downhill",
                "The app is buggy and support is slow",
                "I've been a customer for 10 years",
                "What are you going to do to make this right?"
            ]
        },
        {
            "name": "Unauthorized Changes",
            "turns": [
                "Someone changed my account settings without permission",
                "My address was changed to somewhere I don't know",
                "This is a serious security issue",
                "I need this investigated immediately"
            ]
        },
        {
            "name": "Broken Promise",
            "turns": [
                "I was promised a promotion that I never received",
                "The agent said I'd get 10% back on all purchases",
                "That was 2 months ago",
                "I want the credit I was promised"
            ]
        }
    ],
    
    # ==================== FRAUD SPECIALIST (6 conversations) ====================
    "fraud": [
        {
            "name": "Suspicious Transaction",
            "turns": [
                "There's a transaction I don't recognize on my account",
                "It's for $1,500 from a store in Florida",
                "I've never been to Florida",
                "Block my account and investigate"
            ]
        },
        {
            "name": "Phishing Attempt",
            "turns": [
                "I think I fell for a phishing email",
                "I clicked a link and entered my password",
                "The email looked just like yours",
                "What should I do to protect myself?"
            ]
        },
        {
            "name": "Identity Theft Concern",
            "turns": [
                "I think someone stole my identity",
                "I got a credit card I never applied for",
                "It's in my name at a different address",
                "Help me freeze my credit and investigate"
            ]
        },
        {
            "name": "Account Takeover Attempt",
            "turns": [
                "Someone tried to change my email address",
                "I got a notification about a password reset I didn't request",
                "They also tried to add a new phone number",
                "Lock down my account completely"
            ]
        },
        {
            "name": "Skimming Incident",
            "turns": [
                "I think my card was skimmed at a gas station",
                "Now there are charges at places I've never been",
                "All in the past 48 hours",
                "Cancel my card and refund everything"
            ]
        },
        {
            "name": "Romance Scam Victim",
            "turns": [
                "I think I was scammed by someone online",
                "They asked me to send money, said it was for an emergency",
                "I sent $3,000 through wire transfer",
                "Is there any way to get my money back?"
            ]
        }
    ]
}


async def send_message(session: aiohttp.ClientSession, session_id: str, message: str) -> Dict[str, Any]:
    """Send a message and get response."""
    url = f"{BASE_URL}{API_PREFIX}/sessions/{session_id}/message"
    payload = {
        "text": message
    }
    
    try:
        async with session.post(url, json=payload, timeout=aiohttp.ClientTimeout(total=120)) as response:
            if response.status == 200:
                return await response.json()
            else:
                error_text = await response.text()
                return {"error": f"HTTP {response.status}: {error_text}"}
    except asyncio.TimeoutError:
        return {"error": "Request timed out after 120 seconds"}
    except Exception as e:
        return {"error": str(e)}


async def create_session(session: aiohttp.ClientSession) -> str:
    """Create a new chat session."""
    url = f"{BASE_URL}{API_PREFIX}/sessions/start"
    try:
        async with session.post(url, json={"user_id": "test-user-001", "user_name": "Test User", "channel": "web"}) as response:
            if response.status == 200:
                data = await response.json()
                return data.get("session_id", "")
            else:
                error_text = await response.text()
                print(f"    Session create error: {response.status} - {error_text}")
            return ""
    except Exception as e:
        print(f"Error creating session: {e}")
        return ""


async def run_conversation(
    session: aiohttp.ClientSession, 
    specialist: str, 
    scenario: Dict[str, Any], 
    conv_num: int
) -> Dict[str, Any]:
    """Run a single conversation with 4 turns."""
    session_id = await create_session(session)
    if not session_id:
        return {
            "specialist": specialist,
            "scenario": scenario["name"],
            "success": False,
            "error": "Failed to create session"
        }
    
    results = {
        "specialist": specialist,
        "scenario": scenario["name"],
        "session_id": session_id,
        "turns": [],
        "success": True,
        "total_time": 0
    }
    
    start_time = time.time()
    
    for turn_num, message in enumerate(scenario["turns"], 1):
        turn_start = time.time()
        response = await send_message(session, session_id, message)
        turn_time = time.time() - turn_start
        
        turn_result = {
            "turn": turn_num,
            "user_message": message,
            "response_time": round(turn_time, 2),
        }
        
        if "error" in response:
            turn_result["error"] = response["error"]
            turn_result["success"] = False
            results["success"] = False
        else:
            turn_result["agent_response"] = response.get("response", "")[:500]  # Truncate for readability
            turn_result["agent_type"] = response.get("agent_type", "unknown")
            turn_result["routing"] = response.get("routing", {})
            turn_result["success"] = True
        
        results["turns"].append(turn_result)
        print(f"  Turn {turn_num}/4: {turn_time:.1f}s - {response.get('agent_type', 'error')}")
    
    results["total_time"] = round(time.time() - start_time, 2)
    return results


async def run_all_tests():
    """Run all 60 conversation tests."""
    print("=" * 80)
    print("MULTI-SPECIALIST CUSTOMER SERVICE SYSTEM - 60 CONVERSATION TEST")
    print("=" * 80)
    print(f"Started at: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    print()
    
    all_results = []
    conv_num = 0
    
    # Test health endpoint first
    async with aiohttp.ClientSession() as session:
        try:
            async with session.get(f"{BASE_URL}/health") as response:
                if response.status != 200:
                    print(f"❌ Backend not healthy: {response.status}")
                    return
                print("✅ Backend is healthy")
        except Exception as e:
            print(f"❌ Cannot connect to backend: {e}")
            return
    
    async with aiohttp.ClientSession() as session:
        for specialist, scenarios in TEST_SCENARIOS.items():
            print(f"\n{'='*60}")
            print(f"SPECIALIST: {specialist.upper()} ({len(scenarios)} conversations)")
            print(f"{'='*60}")
            
            for scenario in scenarios:
                conv_num += 1
                print(f"\n[{conv_num}/60] {scenario['name']}")
                
                result = await run_conversation(session, specialist, scenario, conv_num)
                all_results.append(result)
                
                if result["success"]:
                    print(f"  ✅ Completed in {result['total_time']}s")
                else:
                    print(f"  ❌ Failed")
                
                # Small delay between conversations
                await asyncio.sleep(0.5)
    
    # Print summary
    print("\n" + "=" * 80)
    print("TEST SUMMARY")
    print("=" * 80)
    
    successful = sum(1 for r in all_results if r["success"])
    failed = len(all_results) - successful
    
    print(f"Total conversations: {len(all_results)}")
    print(f"Successful: {successful}")
    print(f"Failed: {failed}")
    print(f"Success rate: {successful/len(all_results)*100:.1f}%")
    
    # Group by specialist
    print("\nResults by specialist:")
    for specialist in TEST_SCENARIOS.keys():
        specialist_results = [r for r in all_results if r["specialist"] == specialist]
        specialist_success = sum(1 for r in specialist_results if r.get("success"))
        avg_time = sum(r.get("total_time", 0) for r in specialist_results) / max(len(specialist_results), 1)
        print(f"  {specialist}: {specialist_success}/{len(specialist_results)} success, avg {avg_time:.1f}s")
    
    # Show routing accuracy
    print("\nRouting analysis:")
    routing_matches = 0
    total_first_turns = 0
    for result in all_results:
        if result["turns"]:
            first_turn = result["turns"][0]
            if first_turn.get("success"):
                total_first_turns += 1
                agent_type = first_turn.get("agent_type", "")
                expected = result["specialist"]
                if expected in agent_type.lower():
                    routing_matches += 1
                elif expected == "technical" and "tech" in agent_type.lower():
                    routing_matches += 1
    
    if total_first_turns > 0:
        print(f"  Correct specialist routing: {routing_matches}/{total_first_turns} ({routing_matches/total_first_turns*100:.1f}%)")
    
    # Show failed conversations
    if failed > 0:
        print("\nFailed conversations:")
        for result in all_results:
            if not result["success"]:
                print(f"  - {result['specialist']}: {result['scenario']}")
                for turn in result["turns"]:
                    if not turn.get("success"):
                        print(f"    Turn {turn['turn']}: {turn.get('error', 'Unknown error')}")
    
    # Save detailed results
    report_file = f"test_results_{datetime.now().strftime('%Y%m%d_%H%M%S')}.json"
    with open(report_file, "w") as f:
        json.dump(all_results, f, indent=2)
    print(f"\nDetailed results saved to: {report_file}")
    
    print("\n" + "=" * 80)
    print(f"Completed at: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    print("=" * 80)


if __name__ == "__main__":
    asyncio.run(run_all_tests())
