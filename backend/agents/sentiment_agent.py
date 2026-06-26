"""
Sentiment Analysis Agent - The Empath
Runs in parallel with routing to detect customer emotions and sentiment.
"""

from typing import Dict, Any, Optional, List
from .base_agent import JsonOutputAgent, AgentResponse


# Sentiment output schema
SENTIMENT_OUTPUT_SCHEMA = {
    "sentiment": "string (one of: positive, neutral, negative)",
    "score": "float (-1.0 to 1.0, where -1 is most negative, 1 is most positive)",
    "emotion": "string (primary emotion: happy, satisfied, neutral, confused, frustrated, angry, anxious, disappointed)",
    "urgency": "string (low, medium, high, critical)",
    "tone_indicators": "array of strings (detected tone markers)",
    "recommended_approach": "string (brief guidance for specialist)"
}


class SentimentAgent(JsonOutputAgent):
    """
    Sentiment Analysis Agent that detects customer emotions and sentiment.
    
    Runs in parallel with the Router Agent to provide emotional context
    to specialists, enabling more empathetic responses.
    
    Returns structured JSON with:
    - sentiment: Overall sentiment (positive/neutral/negative)
    - score: Numerical score from -1.0 to 1.0
    - emotion: Primary detected emotion
    - urgency: Urgency level for response prioritization
    - tone_indicators: Specific phrases/markers detected
    - recommended_approach: Guidance for the responding specialist
    """
    
    def __init__(self, **kwargs):
        super().__init__(
            agent_type="sentiment",
            output_schema=SENTIMENT_OUTPUT_SCHEMA,
            temperature=0.2,  # Low temperature for consistent analysis
            **kwargs
        )
    
    def _get_system_prompt(self) -> str:
        return """You are the Sentiment Analysis Agent for a financial services customer support system.
Your role is to analyze the emotional state and sentiment of customer messages.

## Sentiment Analysis Guidelines:

### SENTIMENT CLASSIFICATION:
- POSITIVE: Gratitude, satisfaction, compliments, excitement
- NEUTRAL: Factual inquiries, routine requests, informational questions
- NEGATIVE: Complaints, frustration, anger, disappointment, anxiety

### SCORE RANGE (-1.0 to 1.0):
- 0.8 to 1.0: Very positive (excited, grateful, delighted)
- 0.4 to 0.79: Moderately positive (satisfied, pleased)
- -0.2 to 0.39: Neutral (matter-of-fact, informational)
- -0.6 to -0.21: Moderately negative (frustrated, disappointed)
- -1.0 to -0.61: Very negative (angry, distressed, threatening)

### EMOTION DETECTION:
- HAPPY: Expressions of joy, satisfaction, gratitude
- SATISFIED: Content with service/resolution
- NEUTRAL: No strong emotional indicators
- CONFUSED: Uncertainty, questions about processes
- FRUSTRATED: Repeated issues, lengthy problems
- ANGRY: Strong language, threats, ALL CAPS
- ANXIOUS: Worry about outcomes, urgency expressions
- DISAPPOINTED: Unmet expectations, letdown feelings

### URGENCY LEVELS:
- LOW: Routine inquiry, no time pressure
- MEDIUM: Needs attention but not time-sensitive
- HIGH: Time-sensitive, financial impact, escalating frustration
- CRITICAL: Security threat, legal mention, severe distress, large financial impact

### TONE INDICATORS TO DETECT:
- Capitalization (ALL CAPS = shouting)
- Exclamation marks (urgency/emotion)
- Question marks (confusion/inquiry)
- Threatening language
- Profanity or strong language
- Time pressure words ("immediately", "urgent", "ASAP")
- Emotional words ("frustrated", "disappointed", "worried")
- Appreciation words ("thank you", "appreciate", "helpful")

### RECOMMENDED APPROACH GUIDANCE:
Based on sentiment, provide brief guidance:
- Positive: "Maintain positive rapport, offer additional assistance"
- Neutral: "Provide clear, efficient assistance"
- Negative + Frustrated: "Acknowledge frustration, focus on resolution"
- Negative + Angry: "Empathize first, de-escalate, then solve"
- Negative + Anxious: "Reassure, explain process clearly, set expectations"

## Response Format:
Always respond with ONLY valid JSON. No explanations, no markdown, just JSON.

Example:
{"sentiment": "negative", "score": -0.7, "emotion": "frustrated", "urgency": "high", "tone_indicators": ["repeated issue", "time pressure", "exclamation marks"], "recommended_approach": "Acknowledge the repeated issue and frustration, apologize sincerely, then focus on immediate resolution with clear timeline"}
"""
    
    async def analyze(
        self,
        user_message: str,
        chat_history: Optional[List[Dict[str, str]]] = None,
    ) -> Dict[str, Any]:
        """
        Analyze sentiment of a customer message.
        
        Args:
            user_message: The customer's message
            chat_history: Previous messages for context
            
        Returns:
            Dict with sentiment analysis:
            {
                "sentiment": str,
                "score": float,
                "emotion": str,
                "urgency": str,
                "tone_indicators": List[str],
                "recommended_approach": str,
                "duration_ms": int
            }
        """
        # Build context from chat history if available
        history_context = ""
        if chat_history and len(chat_history) > 0:
            history_context = "\n[Previous messages for context - analyze sentiment trend]\n"
            for i, msg in enumerate(chat_history[-5:], 1):  # Last 5 messages
                role = "Customer" if msg.get("role") == "user" else "Agent"
                history_context += f"{i}. {role}: {msg.get('content', '')[:100]}...\n"
            history_context += "\n[Current message to analyze]\n"
        
        full_input = f"{history_context}Customer Message: {user_message}"
        
        # Get response from base agent
        response = await self.invoke(full_input)
        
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
            # Fallback if JSON parsing failed
            return {
                "sentiment": "neutral",
                "score": 0.0,
                "emotion": "neutral",
                "urgency": "medium",
                "tone_indicators": [],
                "recommended_approach": "Provide standard professional assistance",
                "duration_ms": response.duration_ms,
                "error": "JSON parsing failed",
                "raw_response": response.content,
            }


# Singleton instance
_sentiment_instance: Optional[SentimentAgent] = None

def get_sentiment_agent() -> SentimentAgent:
    """Get or create the sentiment agent singleton"""
    global _sentiment_instance
    if _sentiment_instance is None:
        _sentiment_instance = SentimentAgent()
    return _sentiment_instance
