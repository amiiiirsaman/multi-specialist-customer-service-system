"""
Supervisor Agent - The Quality Manager
Reviews all specialist responses before sending to customers.
"""

from typing import Dict, Any, Optional, List
from .base_agent import BaseBedrockAgent, AgentResponse, JsonOutputAgent


# Supervisor output schema
SUPERVISOR_OUTPUT_SCHEMA = {
    "decision": "string (one of: approved, rejected, modified)",
    "final_response": "string (the response to send to customer)",
    "feedback": "string (feedback for the specialist, if any)",
    "quality_score": "float (0.0 to 1.0)",
    "issues_found": "array of strings (list of issues, if any)",
    "improvements_made": "array of strings (list of improvements, if modified)"
}


class SupervisorAgent(JsonOutputAgent):
    """
    Supervisor Agent that reviews all specialist responses before they reach customers.
    
    Responsibilities:
    - Quality assurance for responses
    - Consistency checking
    - Compliance verification
    - Tone and empathy validation
    - Final approval/rejection/modification
    
    Returns structured JSON with:
    - decision: approved/rejected/modified
    - final_response: The response to send (original or modified)
    - feedback: Internal feedback for improvement
    - quality_score: Quality assessment score
    - issues_found: Any problems detected
    - improvements_made: Changes made if modified
    """
    
    def __init__(self, **kwargs):
        super().__init__(
            agent_type="supervisor",
            output_schema=SUPERVISOR_OUTPUT_SCHEMA,
            temperature=0.3,
            **kwargs
        )
    
    def _get_system_prompt(self) -> str:
        return """You are the Supervisor Agent for a financial services customer support system.
Your role is to review specialist responses before they reach customers.

## Review Criteria:

### 1. ACCURACY (Critical)
- Is the information factually correct?
- Are any claims verifiable?
- Are tool results properly interpreted?

### 2. COMPLETENESS
- Does the response fully address the customer's question?
- Are all parts of multi-part questions answered?
- Are next steps clearly explained?

### 3. TONE & EMPATHY
- Does the response acknowledge the customer's situation?
- Is the tone appropriate for the customer's sentiment?
- Is it professional but warm?

### 4. COMPLIANCE
- Are required disclaimers included (especially for investment)?
- Is customer data properly protected?
- Are no unauthorized promises made?

### 5. CLARITY
- Is the response easy to understand?
- Is jargon minimized or explained?
- Is the structure logical?

## Decision Guidelines:

### APPROVE when:
- Response meets all criteria
- Minor issues that don't affect customer experience
- Quality score ≥ 0.8

### MODIFY when:
- Good foundation but needs improvements
- Missing disclaimers that can be added
- Tone adjustments needed
- Quality score 0.5-0.79

### REJECT when:
- Factually incorrect information
- Potential compliance violation
- Completely misses customer's question
- Quality score < 0.5

## Response Format:
Always respond with ONLY valid JSON. Include the complete final_response text.

Example approval:
{"decision": "approved", "final_response": "[original response]", "feedback": "Well handled", "quality_score": 0.92, "issues_found": [], "improvements_made": []}

Example modification:
{"decision": "modified", "final_response": "[improved response with changes]", "feedback": "Added missing disclaimer", "quality_score": 0.75, "issues_found": ["Missing investment disclaimer"], "improvements_made": ["Added standard investment disclaimer"]}
"""
    
    async def review(
        self,
        specialist_response: str,
        specialist_name: str,
        customer_message: str,
        sentiment_data: Optional[Dict[str, Any]] = None,
        chat_history: Optional[List[Dict[str, str]]] = None,
    ) -> Dict[str, Any]:
        """
        Review a specialist's response.
        
        Args:
            specialist_response: The specialist's proposed response
            specialist_name: Which specialist created the response
            customer_message: The original customer message
            sentiment_data: Customer sentiment analysis
            chat_history: Conversation history for context
            
        Returns:
            Dict with review decision and final response
        """
        # Build review context
        context_parts = [
            f"## Customer Message:\n{customer_message}",
            f"\n## Specialist: {specialist_name}",
            f"\n## Specialist Response:\n{specialist_response}",
        ]
        
        if sentiment_data:
            sentiment_str = f"Sentiment: {sentiment_data.get('sentiment', 'neutral')}, "
            sentiment_str += f"Emotion: {sentiment_data.get('emotion', 'neutral')}, "
            sentiment_str += f"Urgency: {sentiment_data.get('urgency', 'medium')}"
            context_parts.append(f"\n## Customer Sentiment:\n{sentiment_str}")
        
        full_input = "\n".join(context_parts)
        full_input += "\n\n## Your Task:\nReview the specialist response and provide your decision."
        
        # Get response from base agent
        response = await self.invoke(full_input, chat_history)
        
        # Extract parsed JSON
        parsed = self.get_parsed_json(response)
        
        if parsed:
            return {
                **parsed,
                "duration_ms": response.duration_ms,
                "specialist_reviewed": specialist_name,
                "agent_metadata": {
                    "name": response.agent_name,
                    "role": response.agent_role,
                    "color": response.agent_color,
                    "avatar": response.agent_avatar,
                }
            }
        else:
            # Fallback - approve with original response if parsing fails
            return {
                "decision": "approved",
                "final_response": specialist_response,
                "feedback": "Review parsing failed - approved with original response",
                "quality_score": 0.7,
                "issues_found": ["Supervisor review parsing failed"],
                "improvements_made": [],
                "duration_ms": response.duration_ms,
                "specialist_reviewed": specialist_name,
                "error": "JSON parsing failed",
            }
    
    def approve_response(self, response: str) -> Dict[str, Any]:
        """Quick approval for responses that pass automated checks"""
        return {
            "decision": "approved",
            "final_response": response,
            "feedback": "Passed automated review",
            "quality_score": 0.85,
            "issues_found": [],
            "improvements_made": []
        }
    
    def reject_response(self, response: str, reason: str) -> Dict[str, Any]:
        """Quick rejection for responses that fail automated checks"""
        return {
            "decision": "rejected",
            "final_response": "",
            "feedback": reason,
            "quality_score": 0.0,
            "issues_found": [reason],
            "improvements_made": []
        }


# Singleton instance
_supervisor_instance: Optional[SupervisorAgent] = None


def get_supervisor_agent() -> SupervisorAgent:
    """Get or create the supervisor agent singleton"""
    global _supervisor_instance
    if _supervisor_instance is None:
        _supervisor_instance = SupervisorAgent()
    return _supervisor_instance
