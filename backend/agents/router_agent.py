"""
Router Agent - The Dispatcher
First point of contact that analyzes queries and routes to appropriate specialists.
"""

from typing import Dict, Any, Optional, List
from .base_agent import JsonOutputAgent, AgentResponse


# Router output schema
ROUTER_OUTPUT_SCHEMA = {
    "primary_specialist": "string (one of: account, transaction, fraud, investment, loan, insurance, technical, billing, compliance)",
    "secondary_specialist": "string or null (optional secondary specialist for multi-intent queries)",
    "confidence": "float (0.0 to 1.0)",
    "intent_summary": "string (brief summary of customer intent)",
    "requires_escalation": "boolean (true if query is complex or sensitive)"
}

SPECIALIST_DESCRIPTIONS = """
Available specialists and their domains:

1. ACCOUNT - Account Management Specialist (The Administrator)
   - User account creation, updates, deletion
   - Profile management, preferences
   - Password reset, 2FA setup
   - Account verification, security settings
   - DO NOT handle: account balances or transactions (use TRANSACTION for those)

2. TRANSACTION - Transaction Specialist (The Banker)
   - **Account balance inquiries** (checking balance, available funds)
   - Transaction history and details
   - Payment status and processing
   - Refunds and reversals
   - Statements and account summaries
   - Keywords: balance, transactions, payment, transfer, statement, history

3. FRAUD - Fraud Prevention Specialist (The Security Officer)
   - Suspicious activity reports
   - Card freezing/unfreezing
   - Unauthorized transactions
   - Security alerts and investigations
   - Keywords: fraud, suspicious, unauthorized, stolen, hacked, security breach

4. INVESTMENT - Investment Advisor Specialist (The Financial Planner)
   - Portfolio performance inquiries
   - Market data and research
   - Investment screening
   - General investment education (no personalized advice)
   - Keywords: portfolio, stocks, bonds, investments, market, returns

5. LOAN - Loan & Credit Specialist (The Loan Officer)
   - Loan applications and status
   - Credit line inquiries
   - Payment calculations
   - Refinancing options
   - Keywords: loan, mortgage, credit, APR, interest rate, borrow

6. INSURANCE - Insurance Specialist (The Insurer)
   - Policy information and details
   - Claim filing and status
   - Coverage quotes
   - Beneficiary updates
   - Keywords: insurance, policy, claim, coverage, premium, beneficiary

7. TECHNICAL - Technical Support Specialist (The IT Helper)
   - App and website issues
   - Login problems (not password reset)
   - Error troubleshooting
   - System status inquiries
   - Keywords: error, bug, crash, not working, can't access, app issue
   - DO NOT handle: account information, balances, or transactions

8. BILLING - Billing & Disputes Specialist (The Accountant)
   - Billing statements and history
   - Charge disputes
   - Fee explanations
   - Payment plans setup
   - Keywords: bill, fee, charge, dispute, invoice

9. COMPLIANCE - Compliance & Regulatory Specialist (The Regulator)
   - Regulatory questions
   - Data access requests (GDPR, CCPA)
   - Legal documentation
   - Policy clarifications
   - Keywords: compliance, regulation, GDPR, legal, privacy
"""


class RouterAgent(JsonOutputAgent):
    """
    Router Agent that classifies customer queries and routes to appropriate specialists.
    
    Returns structured JSON with:
    - primary_specialist: Main specialist to handle the query
    - secondary_specialist: Optional second specialist for multi-intent queries
    - confidence: Confidence score (0.0-1.0) in the routing decision
    - intent_summary: Brief summary of the customer's intent
    - requires_escalation: Whether the query needs supervisor attention
    """
    
    def __init__(self, **kwargs):
        super().__init__(
            agent_type="router",
            output_schema=ROUTER_OUTPUT_SCHEMA,
            temperature=0.2,  # Low temperature for consistent routing
            **kwargs
        )
    
    def _get_system_prompt(self) -> str:
        return f"""You are the Router Agent for a financial services customer support system.
Your role is to analyze customer queries and route them to the most appropriate specialist.

{SPECIALIST_DESCRIPTIONS}

## Routing Guidelines:

1. SINGLE INTENT: Most queries have one clear intent. Route to the single best specialist.

2. MULTI-INTENT: If the customer mentions multiple distinct issues:
   - Set primary_specialist to the most urgent/important issue
   - Set secondary_specialist to the second issue
   - Example: "I need to dispute a charge and freeze my card" → primary: billing, secondary: fraud

3. CONFIDENCE SCORING:
   - 0.9-1.0: Very clear intent, obvious specialist match
   - 0.7-0.89: Clear intent with some ambiguity
   - 0.5-0.69: Moderate ambiguity, multiple specialists could apply
   - Below 0.5: Unclear intent, may need clarification

4. ESCALATION FLAGS:
   - Set requires_escalation=true for:
     - Legal threats or regulatory complaints
     - Requests involving large amounts (>$10,000)
     - Emotional distress or frustration
     - Complex multi-system issues
     - VIP or high-value customer mentions

5. NEVER:
   - Route to a specialist that doesn't exist
   - Make assumptions about missing information
   - Provide the actual response (that's the specialist's job)

## IMPORTANT - Follow-up Questions:
When analyzing chat history, look for the LAST specialist that responded.
If the current message is a follow-up question about the same topic that specialist just discussed
(e.g., "explain more", "tell me more about that", "what about X you mentioned"),
route back to that SAME specialist. The specialist has the context and should continue the conversation.

Examples:
- If Investment Advisor just discussed Vanguard funds, and user asks "explain more about VWINX" → route to INVESTMENT
- If Fraud specialist just discussed suspicious activity, and user asks "what happens next?" → route to FRAUD
- If Loan specialist just discussed rates, and user asks "how does that compare to refinancing?" → route to LOAN

## Response Format:
Always respond with ONLY valid JSON. No explanations, no markdown, just JSON.

Example valid response:
{{"primary_specialist": "fraud", "secondary_specialist": null, "confidence": 0.95, "intent_summary": "Customer reports unauthorized transaction", "requires_escalation": false}}
"""
    
    async def route(
        self,
        user_message: str,
        chat_history: Optional[List[Dict[str, str]]] = None,
        customer_context: Optional[Dict[str, Any]] = None,
    ) -> Dict[str, Any]:
        """
        Route a customer message to the appropriate specialist(s).
        
        Args:
            user_message: The customer's message
            chat_history: Previous messages in the conversation
            customer_context: Additional context (customer tier, account info, etc.)
            
        Returns:
            Dict with routing decision:
            {
                "primary_specialist": str,
                "secondary_specialist": str | None,
                "confidence": float,
                "intent_summary": str,
                "requires_escalation": bool,
                "duration_ms": int
            }
        """
        # Add customer context to the message if provided
        context_prefix = ""
        if customer_context:
            context_parts = []
            if customer_context.get("customer_tier"):
                context_parts.append(f"Customer Tier: {customer_context['customer_tier']}")
            if customer_context.get("account_age_days"):
                context_parts.append(f"Account Age: {customer_context['account_age_days']} days")
            if customer_context.get("recent_issues"):
                context_parts.append(f"Recent Issues: {customer_context['recent_issues']}")
            if context_parts:
                context_prefix = f"[Customer Context: {', '.join(context_parts)}]\n\n"
        
        full_input = f"{context_prefix}Customer Message: {user_message}"
        
        # Get response from base agent
        response = await self.invoke(full_input, chat_history)
        
        # Extract parsed JSON
        parsed = self.get_parsed_json(response)
        
        if parsed:
            return {
                **parsed,
                "duration_ms": response.duration_ms,
                "agent_metadata": {
                    "name": response.agent_name,
                    "role": response.agent_role,
                    "color": response.agent_color,
                    "avatar": response.agent_avatar,
                }
            }
        else:
            # Fallback if JSON parsing failed - try to extract specialist from keywords
            user_msg_lower = user_message.lower()
            fallback_specialist = "account"  # Better default than technical
            
            # Priority-ordered keyword detection (most specific phrases first)
            # FRAUD - Check first as it's security-critical
            if any(kw in user_msg_lower for kw in [
                "fraud", "suspicious", "unauthorized", "stolen", "hacked", 
                "security breach", "didn't make", "didn't authorize", "not me",
                "freeze my card", "block my card", "identity theft", "phishing"
            ]):
                fallback_specialist = "fraud"
            # LOAN - Check before transaction to handle "loan balance"
            elif any(kw in user_msg_lower for kw in [
                "loan", "mortgage", "credit limit", "refinance", "apr", "borrow",
                "loan balance", "lending", "credit score"
            ]):
                fallback_specialist = "loan"
            # INVESTMENT - Check before transaction to handle "investment balance"
            elif any(kw in user_msg_lower for kw in [
                "portfolio", "investment", "stock", "market", "mutual fund",
                "rebalance", "dividend", "etf", "retirement account", "ira", "401k"
            ]):
                fallback_specialist = "investment"
            # BILLING - Check before transaction to handle "payment plan"
            elif any(kw in user_msg_lower for kw in [
                "bill", "fee", "invoice", "charged twice", "double charge",
                "payment plan", "statement", "monthly fee", "dispute"
            ]):
                fallback_specialist = "billing"
            # TRANSACTION - General money movement queries
            elif any(kw in user_msg_lower for kw in [
                "balance", "transaction", "payment", "transfer", "refund", 
                "deposit", "withdrawal", "pending", "clear"
            ]):
                fallback_specialist = "transaction"
            # ACCOUNT - Profile and authentication
            elif any(kw in user_msg_lower for kw in [
                "password", "2fa", "two-factor", "profile", "close account", 
                "update my", "email", "phone number", "account status"
            ]):
                fallback_specialist = "account"
            # INSURANCE
            elif any(kw in user_msg_lower for kw in [
                "insurance", "policy", "claim", "coverage", "premium", "deductible"
            ]):
                fallback_specialist = "insurance"
            # COMPLIANCE
            elif any(kw in user_msg_lower for kw in [
                "compliance", "regulation", "gdpr", "legal", "privacy", "data request"
            ]):
                fallback_specialist = "compliance"
            # TECHNICAL - Last resort for tech issues
            elif any(kw in user_msg_lower for kw in [
                "error", "bug", "crash", "not working", "app issue", "can't login",
                "website", "mobile app", "browser"
            ]):
                fallback_specialist = "technical"
            
            return {
                "primary_specialist": fallback_specialist,
                "secondary_specialist": None,
                "confidence": 0.4,
                "intent_summary": f"Keyword-based routing to {fallback_specialist}",
                "requires_escalation": False,
                "duration_ms": response.duration_ms,
                "fallback_used": True,
            }


# Singleton instance for easy import
_router_instance: Optional[RouterAgent] = None

def get_router_agent() -> RouterAgent:
    """Get or create the router agent singleton"""
    global _router_instance
    if _router_instance is None:
        _router_instance = RouterAgent()
    return _router_instance
