"""
LangGraph Orchestration Workflow
Multi-Agent Customer Service Orchestration System
"""

import asyncio
import time
from typing import Dict, Any, Optional, List, TypedDict, Annotated, Literal
from dataclasses import dataclass, field
from enum import Enum

from langgraph.graph import StateGraph, END
from langgraph.graph.message import add_messages

from agents import (
    get_router_agent,
    get_sentiment_agent,
    get_supervisor_agent,
    get_specialist,
)
from config import get_settings, AGENT_METADATA

settings = get_settings()


# =====================================================
# State Definitions
# =====================================================

class WorkflowStatus(str, Enum):
    """Workflow execution status"""
    PENDING = "pending"
    ROUTING = "routing"
    PROCESSING = "processing"
    REVIEWING = "reviewing"
    COMPLETED = "completed"
    FAILED = "failed"
    ESCALATED = "escalated"


class AgentState(TypedDict):
    """State passed between nodes in the workflow"""
    # Input
    session_id: str
    user_id: str
    user_message: str
    chat_history: List[Dict[str, str]]
    user_context: Optional[Dict[str, Any]]
    
    # Routing
    routing_decision: Optional[Dict[str, Any]]
    primary_specialist: Optional[str]
    secondary_specialist: Optional[str]
    routing_confidence: float
    
    # Sentiment
    sentiment_data: Optional[Dict[str, Any]]
    
    # Specialist Response
    specialist_responses: List[Dict[str, Any]]
    current_specialist: Optional[str]
    
    # Supervisor Review
    supervisor_review: Optional[Dict[str, Any]]
    review_iterations: int
    max_review_iterations: int
    
    # Final Output
    final_response: Optional[str]
    final_agent_name: Optional[str]
    final_agent_metadata: Optional[Dict[str, Any]]
    
    # Workflow Status
    status: str
    error: Optional[str]
    
    # Performance Metrics
    metrics: Dict[str, int]  # duration_ms by stage


# =====================================================
# Workflow Nodes
# =====================================================

async def route_and_analyze_node(state: AgentState) -> AgentState:
    """
    Parallel execution of Router and Sentiment agents.
    This is the first node in the workflow.
    """
    start_time = time.time()
    state["status"] = WorkflowStatus.ROUTING.value
    
    try:
        # Run router and sentiment in parallel
        router_agent = get_router_agent()
        sentiment_agent = get_sentiment_agent()
        
        # Execute both analyses concurrently
        routing_task = router_agent.route(
            state["user_message"],
            state.get("chat_history"),
            state.get("user_context"),
        )
        sentiment_task = sentiment_agent.analyze(
            state["user_message"],
            state.get("chat_history"),
        )
        
        routing_result, sentiment_result = await asyncio.gather(
            routing_task, sentiment_task
        )
        
        # Update state with results
        state["routing_decision"] = routing_result
        state["primary_specialist"] = routing_result.get("primary_specialist")
        state["secondary_specialist"] = routing_result.get("secondary_specialist")
        state["routing_confidence"] = routing_result.get("confidence", 0.5)
        state["sentiment_data"] = sentiment_result
        
        # Track metrics
        duration_ms = int((time.time() - start_time) * 1000)
        state["metrics"]["routing"] = duration_ms
        
        state["status"] = WorkflowStatus.PROCESSING.value
        
    except Exception as e:
        state["status"] = WorkflowStatus.FAILED.value
        state["error"] = f"Routing failed: {str(e)}"
    
    return state


async def specialist_node(state: AgentState) -> AgentState:
    """
    Execute specialist agent(s) based on routing decision.
    Handles both single and multi-intent queries.
    """
    start_time = time.time()
    
    try:
        specialists_to_call = [state["primary_specialist"]]
        if state.get("secondary_specialist"):
            specialists_to_call.append(state["secondary_specialist"])
        
        responses = []
        
        for specialist_type in specialists_to_call:
            if specialist_type:
                state["current_specialist"] = specialist_type
                specialist = get_specialist(specialist_type)
                
                response = await specialist.handle_query(
                    user_message=state["user_message"],
                    chat_history=state.get("chat_history"),
                    user_context=state.get("user_context"),
                    sentiment_data=state.get("sentiment_data"),
                )
                
                responses.append({
                    "specialist_type": specialist_type,
                    "content": response.content,
                    "agent_name": response.agent_name,
                    "agent_role": response.agent_role,
                    "agent_color": response.agent_color,
                    "agent_avatar": response.agent_avatar,
                    "tools_used": response.tools_used,
                    "duration_ms": response.duration_ms,
                })
        
        state["specialist_responses"] = responses
        
        # Track metrics
        duration_ms = int((time.time() - start_time) * 1000)
        state["metrics"]["specialist"] = duration_ms
        
        state["status"] = WorkflowStatus.REVIEWING.value
        
    except Exception as e:
        state["status"] = WorkflowStatus.FAILED.value
        state["error"] = f"Specialist processing failed: {str(e)}"
    
    return state


async def supervisor_review_node(state: AgentState) -> AgentState:
    """
    Supervisor reviews specialist response(s) for quality.
    May approve, modify, or reject responses.
    """
    start_time = time.time()
    
    try:
        supervisor = get_supervisor_agent()
        
        # Combine responses if multiple specialists were involved
        if len(state["specialist_responses"]) == 1:
            specialist_response = state["specialist_responses"][0]["content"]
            specialist_name = state["specialist_responses"][0]["agent_name"]
        else:
            # Combine multiple specialist responses
            combined_parts = []
            specialist_names = []
            for resp in state["specialist_responses"]:
                combined_parts.append(f"**{resp['agent_name']}:**\n{resp['content']}")
                specialist_names.append(resp["agent_name"])
            specialist_response = "\n\n---\n\n".join(combined_parts)
            specialist_name = " & ".join(specialist_names)
        
        # Perform review
        review_result = await supervisor.review(
            specialist_response=specialist_response,
            specialist_name=specialist_name,
            customer_message=state["user_message"],
            sentiment_data=state.get("sentiment_data"),
            chat_history=state.get("chat_history"),
        )
        
        state["supervisor_review"] = review_result
        state["review_iterations"] = state.get("review_iterations", 0) + 1
        
        # Set final response based on review
        if review_result["decision"] in ["approved", "modified"]:
            state["final_response"] = review_result["final_response"]
            
            # Determine which agent gets credit
            if len(state["specialist_responses"]) == 1:
                resp = state["specialist_responses"][0]
                state["final_agent_name"] = resp["agent_name"]
                state["final_agent_metadata"] = {
                    "type": resp["specialist_type"],
                    "name": resp["agent_name"],
                    "role": resp["agent_role"],
                    "color": resp["agent_color"],
                    "avatar": resp["agent_avatar"],
                }
            else:
                # Multi-specialist response
                state["final_agent_name"] = "Multi-Specialist Team"
                state["final_agent_metadata"] = {
                    "type": "multi",
                    "name": "Multi-Specialist Team",
                    "role": "Collaborative Response",
                    "color": AGENT_METADATA["supervisor"]["color"],
                    "avatar": "👥",
                    "specialists_involved": [r["specialist_type"] for r in state["specialist_responses"]],
                }
            
            state["status"] = WorkflowStatus.COMPLETED.value
        else:
            # Rejected - check if we should retry or escalate
            if state["review_iterations"] >= state.get("max_review_iterations", 2):
                state["status"] = WorkflowStatus.ESCALATED.value
                state["final_response"] = "I apologize, but I need to escalate your request to a human representative for the best assistance. Someone will be with you shortly."
                state["final_agent_name"] = "System"
                state["final_agent_metadata"] = {
                    "type": "system",
                    "name": "System",
                    "role": "Escalation",
                    "color": "#666666",
                    "avatar": "⚠️",
                }
            else:
                state["status"] = WorkflowStatus.PROCESSING.value
        
        # Track metrics
        duration_ms = int((time.time() - start_time) * 1000)
        state["metrics"]["supervisor"] = duration_ms
        
    except Exception as e:
        state["status"] = WorkflowStatus.FAILED.value
        state["error"] = f"Supervisor review failed: {str(e)}"
    
    return state


def should_continue_review(state: AgentState) -> str:
    """
    Conditional edge function to determine next step after supervisor review.
    """
    if state["status"] == WorkflowStatus.COMPLETED.value:
        return "complete"
    elif state["status"] == WorkflowStatus.ESCALATED.value:
        return "complete"
    elif state["status"] == WorkflowStatus.FAILED.value:
        return "complete"
    elif state["status"] == WorkflowStatus.PROCESSING.value:
        # Need to retry specialist
        return "retry_specialist"
    else:
        return "complete"


# =====================================================
# Workflow Graph Construction
# =====================================================

def create_customer_service_workflow() -> StateGraph:
    """
    Create the LangGraph workflow for customer service.
    
    Flow:
    1. route_and_analyze: Parallel routing + sentiment analysis
    2. specialist: Execute appropriate specialist(s)
    3. supervisor_review: Quality review with approval/rejection/modification
    4. Conditional: Complete or retry
    """
    
    # Create the state graph
    workflow = StateGraph(AgentState)
    
    # Add nodes
    workflow.add_node("route_and_analyze", route_and_analyze_node)
    workflow.add_node("specialist", specialist_node)
    workflow.add_node("supervisor_review", supervisor_review_node)
    
    # Add edges
    workflow.set_entry_point("route_and_analyze")
    workflow.add_edge("route_and_analyze", "specialist")
    workflow.add_edge("specialist", "supervisor_review")
    
    # Add conditional edge from supervisor
    workflow.add_conditional_edges(
        "supervisor_review",
        should_continue_review,
        {
            "complete": END,
            "retry_specialist": "specialist",
        }
    )
    
    return workflow


# =====================================================
# Orchestrator Class
# =====================================================

class CustomerServiceOrchestrator:
    """
    Main orchestrator for the customer service workflow.
    Manages workflow execution and state.
    """
    
    def __init__(self):
        self.workflow = create_customer_service_workflow()
        self.app = self.workflow.compile()
    
    async def process_message(
        self,
        session_id: str,
        user_id: str,
        user_message: str,
        chat_history: Optional[List[Dict[str, str]]] = None,
        user_context: Optional[Dict[str, Any]] = None,
    ) -> Dict[str, Any]:
        """
        Process a customer message through the full workflow.
        
        Args:
            session_id: Current session identifier
            user_id: Customer user ID
            user_message: The customer's message
            chat_history: Previous messages in conversation
            user_context: Additional customer context
            
        Returns:
            Dict with final response and workflow metadata
        """
        start_time = time.time()
        
        # Initialize state
        initial_state: AgentState = {
            "session_id": session_id,
            "user_id": user_id,
            "user_message": user_message,
            "chat_history": chat_history or [],
            "user_context": user_context,
            "routing_decision": None,
            "primary_specialist": None,
            "secondary_specialist": None,
            "routing_confidence": 0.0,
            "sentiment_data": None,
            "specialist_responses": [],
            "current_specialist": None,
            "supervisor_review": None,
            "review_iterations": 0,
            "max_review_iterations": 2,
            "final_response": None,
            "final_agent_name": None,
            "final_agent_metadata": None,
            "status": WorkflowStatus.PENDING.value,
            "error": None,
            "metrics": {},
        }
        
        try:
            # Execute workflow
            final_state = await self.app.ainvoke(initial_state)
            
            # Calculate total duration
            total_duration_ms = int((time.time() - start_time) * 1000)
            final_state["metrics"]["total"] = total_duration_ms
            
            return {
                "success": final_state["status"] == WorkflowStatus.COMPLETED.value,
                "session_id": session_id,
                "response": final_state["final_response"],
                "agent_name": final_state["final_agent_name"],
                "agent_metadata": final_state["final_agent_metadata"],
                "sentiment": final_state["sentiment_data"],
                "routing": {
                    "primary": final_state["primary_specialist"],
                    "secondary": final_state["secondary_specialist"],
                    "confidence": final_state["routing_confidence"],
                },
                "review": final_state["supervisor_review"],
                "status": final_state["status"],
                "metrics": final_state["metrics"],
                "error": final_state.get("error"),
            }
            
        except Exception as e:
            total_duration_ms = int((time.time() - start_time) * 1000)
            return {
                "success": False,
                "session_id": session_id,
                "response": "I apologize, but I encountered an error processing your request. Please try again.",
                "agent_name": "System",
                "agent_metadata": {
                    "type": "system",
                    "name": "System",
                    "role": "Error Handler",
                    "color": "#EF4444",
                    "avatar": "⚠️",
                },
                "sentiment": None,
                "routing": None,
                "review": None,
                "status": WorkflowStatus.FAILED.value,
                "metrics": {"total": total_duration_ms},
                "error": str(e),
            }
    
    def get_workflow_visualization(self) -> str:
        """Get a text visualization of the workflow"""
        return """
        ┌─────────────────────────────────────────────────────────────┐
        │                   Customer Message                           │
        └─────────────────────────────────────────────────────────────┘
                                    │
                                    ▼
        ┌─────────────────────────────────────────────────────────────┐
        │              ROUTE & ANALYZE (Parallel)                      │
        │  ┌──────────────────┐    ┌──────────────────┐               │
        │  │   Router Agent   │    │ Sentiment Agent  │               │
        │  │  (Dispatcher)    │    │   (The Empath)   │               │
        │  └────────┬─────────┘    └────────┬─────────┘               │
        │           │                       │                          │
        │           ▼                       ▼                          │
        │  primary_specialist        sentiment_data                    │
        │  secondary_specialist      emotion, urgency                  │
        │  confidence                recommended_approach              │
        └─────────────────────────────────────────────────────────────┘
                                    │
                                    ▼
        ┌─────────────────────────────────────────────────────────────┐
        │                    SPECIALIST NODE                           │
        │                                                              │
        │  ┌────────────┐ ┌────────────┐ ┌────────────┐               │
        │  │  Account   │ │Transaction │ │   Fraud    │ ...           │
        │  │ Specialist │ │ Specialist │ │ Specialist │               │
        │  └────────────┘ └────────────┘ └────────────┘               │
        │                                                              │
        │  (Routes to 1 or 2 specialists based on intent)              │
        └─────────────────────────────────────────────────────────────┘
                                    │
                                    ▼
        ┌─────────────────────────────────────────────────────────────┐
        │                 SUPERVISOR REVIEW                            │
        │                                                              │
        │  ┌──────────────────────────────────────────┐               │
        │  │         Supervisor Agent                  │               │
        │  │        (Quality Manager)                  │               │
        │  │                                           │               │
        │  │  • Quality Check                          │               │
        │  │  • Compliance Verification                │               │
        │  │  • Tone Validation                        │               │
        │  │                                           │               │
        │  │  Decision: APPROVED / MODIFIED / REJECTED │               │
        │  └──────────────────────────────────────────┘               │
        └─────────────────────────────────────────────────────────────┘
                                    │
                    ┌───────────────┼───────────────┐
                    │               │               │
                    ▼               ▼               ▼
              ┌─────────┐    ┌──────────┐    ┌──────────┐
              │APPROVED │    │ MODIFIED │    │ REJECTED │
              │         │    │          │    │          │
              │ Send as │    │  Send    │    │  Retry   │
              │   is    │    │ modified │    │    or    │
              │         │    │          │    │ Escalate │
              └────┬────┘    └────┬─────┘    └────┬─────┘
                   │              │               │
                   └──────────────┼───────────────┘
                                  │
                                  ▼
        ┌─────────────────────────────────────────────────────────────┐
        │                    FINAL RESPONSE                            │
        │                                                              │
        │  response: "..."                                             │
        │  agent_name: "Account Management Specialist"                 │
        │  sentiment: {...}                                            │
        │  metrics: {routing: 450ms, specialist: 1800ms, total: 3200ms}│
        └─────────────────────────────────────────────────────────────┘
        """


# Singleton orchestrator
_orchestrator_instance: Optional[CustomerServiceOrchestrator] = None


def get_orchestrator() -> CustomerServiceOrchestrator:
    """Get or create the orchestrator singleton"""
    global _orchestrator_instance
    if _orchestrator_instance is None:
        _orchestrator_instance = CustomerServiceOrchestrator()
    return _orchestrator_instance
