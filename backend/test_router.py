"""
Test script for Router Agent - Tests all 30 scenarios
"""
import asyncio
import sys
sys.path.insert(0, '.')

from agents.router_agent import RouterAgent

async def test_routing():
    # Create fresh router instance (not singleton)
    router = RouterAgent()
    
    test_cases = [
        # Account & Profile (Expected: account)
        ("I need to reset my password", "account"),
        ("How do I enable two-factor authentication?", "account"),
        ("Update my email address", "account"),
        ("I want to close my account", "account"),
        ("What's my current account status?", "account"),
        
        # Transactions & Balances (Expected: transaction)
        ("What's my current balance?", "transaction"),
        ("Show me my recent transactions", "transaction"),
        ("Where is my payment I made yesterday?", "transaction"),
        ("I need a refund for order #12345", "transaction"),
        ("When will my pending deposit clear?", "transaction"),
        
        # Fraud & Security (Expected: fraud)
        ("I see a charge I didn't make", "fraud"),
        ("Someone hacked my account", "fraud"),
        ("Freeze my card immediately", "fraud"),
        ("I got a suspicious email asking for my PIN", "fraud"),
        ("Report unauthorized access", "fraud"),
        
        # Investments (Expected: investment)
        ("How is my portfolio performing?", "investment"),
        ("What's the current stock price of Apple?", "investment"),
        ("Should I rebalance my investments?", "investment"),
        ("Show me my investment returns this year", "investment"),
        ("What mutual funds do you offer?", "investment"),
        
        # Loans & Credit (Expected: loan)
        ("What's my current loan balance?", "loan"),
        ("I want to apply for a mortgage", "loan"),
        ("What's my credit limit?", "loan"),
        ("Can I refinance my car loan?", "loan"),
        ("What's the APR on your personal loans?", "loan"),
        
        # Billing & Disputes (Expected: billing)
        ("I was charged twice for the same thing", "billing"),
        ("Explain this fee on my statement", "billing"),
        ("I want to set up a payment plan", "billing"),
        ("Dispute this charge from last week", "billing"),
        ("Why did my monthly fee increase?", "billing"),
    ]
    
    print("=" * 70)
    print("ROUTER AGENT TEST - 30 Scenarios")
    print("=" * 70)
    
    passed = 0
    failed = 0
    
    for query, expected in test_cases:
        try:
            result = await router.route(query)
            actual = result.get('primary_specialist', 'NONE')
            confidence = result.get('confidence', 0)
            fallback = result.get('fallback_used', False)
            
            if actual == expected:
                status = "✓ PASS"
                passed += 1
            else:
                status = "✗ FAIL"
                failed += 1
            
            print(f"\n{status}")
            print(f"  Query: \"{query}\"")
            print(f"  Expected: {expected}, Got: {actual} (confidence: {confidence:.2f})")
            if fallback:
                print(f"  Note: Used keyword fallback")
                
        except Exception as e:
            print(f"\n✗ ERROR")
            print(f"  Query: \"{query}\"")
            print(f"  Error: {str(e)}")
            failed += 1
    
    print("\n" + "=" * 70)
    print(f"RESULTS: {passed} passed, {failed} failed out of {len(test_cases)}")
    print("=" * 70)
    
    return passed, failed

if __name__ == "__main__":
    passed, failed = asyncio.run(test_routing())
    sys.exit(0 if failed == 0 else 1)
