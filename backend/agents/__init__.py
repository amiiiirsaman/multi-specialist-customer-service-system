"""
Agents Package
Multi-Specialist Customer Service Agent System
"""

from .base_agent import BaseBedrockAgent, JsonOutputAgent, AgentResponse
from .router_agent import RouterAgent, get_router_agent
from .sentiment_agent import SentimentAgent, get_sentiment_agent
from .supervisor_agent import SupervisorAgent, get_supervisor_agent
from .specialists import (
    SpecialistAgent,
    AccountSpecialist,
    TransactionSpecialist,
    FraudSpecialist,
    InvestmentSpecialist,
    LoanSpecialist,
    InsuranceSpecialist,
    TechnicalSpecialist,
    BillingSpecialist,
    ComplianceSpecialist,
    get_specialist,
    get_all_specialists,
    SPECIALIST_CLASSES,
)

__all__ = [
    # Base classes
    "BaseBedrockAgent",
    "JsonOutputAgent",
    "AgentResponse",
    
    # Router
    "RouterAgent",
    "get_router_agent",
    
    # Sentiment
    "SentimentAgent",
    "get_sentiment_agent",
    
    # Supervisor
    "SupervisorAgent",
    "get_supervisor_agent",
    
    # Specialists
    "SpecialistAgent",
    "AccountSpecialist",
    "TransactionSpecialist",
    "FraudSpecialist",
    "InvestmentSpecialist",
    "LoanSpecialist",
    "InsuranceSpecialist",
    "TechnicalSpecialist",
    "BillingSpecialist",
    "ComplianceSpecialist",
    "get_specialist",
    "get_all_specialists",
    "SPECIALIST_CLASSES",
]
