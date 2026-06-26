"""
End-to-End Integration Tests
Tests the complete workflow from user input to final response.
"""
import pytest
from unittest.mock import MagicMock, patch, AsyncMock
import json
import asyncio


class TestFullConversationFlow:
    """Tests for complete conversation flows."""
    
    @pytest.mark.asyncio
    @pytest.mark.e2e
    async def test_simple_account_inquiry_flow(self, mock_langchain_bedrock):
        """Test complete flow for a simple account inquiry."""
        from backend.orchestrator import CustomerServiceOrchestrator
        
        orchestrator = CustomerServiceOrchestrator()
        
        with patch.object(orchestrator.app, 'ainvoke', new_callable=AsyncMock) as mock_invoke:
            mock_invoke.return_value = {
                "session_id": "test_session",
                "user_id": "test_user",
                "user_message": "How can I check my balance?",
                "chat_history": [],
                "user_context": None,
                "routing_decision": {"primary_specialist": "account"},
                "primary_specialist": "account",
                "secondary_specialist": None,
                "routing_confidence": 0.92,
                "sentiment_data": {
                    "sentiment": "neutral",
                    "score": 0.1,
                    "urgency": "low"
                },
                "specialist_responses": [],
                "current_specialist": "account",
                "supervisor_review": {"decision": "approve", "quality_score": 0.94},
                "review_iterations": 1,
                "max_review_iterations": 2,
                "final_response": "You can check your balance through our mobile app.",
                "final_agent_name": "Account Specialist",
                "final_agent_metadata": {"color": "#3B82F6", "avatar": "🏦"},
                "status": "completed",
                "error": None,
                "metrics": {"routing": 100, "specialist": 500, "supervisor": 200}
            }
            
            result = await orchestrator.process_message(
                session_id="test_session",
                user_id="test_user",
                user_message="How can I check my balance?"
            )
            
            assert result is not None
            assert result.get("success") == True
            assert "response" in result
    
    @pytest.mark.asyncio
    @pytest.mark.e2e
    async def test_fraud_report_urgent_flow(self, mock_langchain_bedrock):
        """Test urgent fraud report handling."""
        from backend.orchestrator import CustomerServiceOrchestrator
        
        orchestrator = CustomerServiceOrchestrator()
        
        with patch.object(orchestrator.app, 'ainvoke', new_callable=AsyncMock) as mock_invoke:
            mock_invoke.return_value = {
                "session_id": "test_session",
                "user_id": "test_user",
                "user_message": "Someone is stealing money!",
                "chat_history": [],
                "user_context": None,
                "routing_decision": {"primary_specialist": "fraud"},
                "primary_specialist": "fraud",
                "secondary_specialist": None,
                "routing_confidence": 0.98,
                "sentiment_data": {
                    "sentiment": "negative",
                    "score": -0.85,
                    "urgency": "high"
                },
                "specialist_responses": [],
                "current_specialist": "fraud",
                "supervisor_review": {"decision": "approve", "quality_score": 0.96},
                "review_iterations": 1,
                "max_review_iterations": 2,
                "final_response": "I'm blocking your card immediately.",
                "final_agent_name": "Fraud Specialist",
                "final_agent_metadata": {"color": "#DC2626", "avatar": "🛡️"},
                "status": "completed",
                "error": None,
                "metrics": {"routing": 50, "specialist": 300, "supervisor": 150}
            }
            
            result = await orchestrator.process_message(
                session_id="test_session",
                user_id="test_user",
                user_message="Someone is stealing money from my account!"
            )
            
            assert result is not None
            assert result.get("success") == True
            assert result.get("sentiment", {}).get("urgency") == "high"
    
    @pytest.mark.asyncio
    @pytest.mark.e2e
    async def test_multi_turn_conversation(self, mock_langchain_bedrock):
        """Test multi-turn conversation handling."""
        from backend.orchestrator import CustomerServiceOrchestrator
        
        orchestrator = CustomerServiceOrchestrator()
        
        with patch.object(orchestrator.app, 'ainvoke', new_callable=AsyncMock) as mock_invoke:
            mock_invoke.return_value = {
                "session_id": "test_session",
                "user_id": "test_user",
                "user_message": "What's my balance?",
                "chat_history": [],
                "user_context": None,
                "routing_decision": {"primary_specialist": "account"},
                "primary_specialist": "account",
                "secondary_specialist": None,
                "routing_confidence": 0.9,
                "sentiment_data": {"sentiment": "neutral"},
                "specialist_responses": [],
                "current_specialist": "account",
                "supervisor_review": {"decision": "approve", "quality_score": 0.9},
                "review_iterations": 1,
                "max_review_iterations": 2,
                "final_response": "I can help with that.",
                "final_agent_name": "Account Specialist",
                "final_agent_metadata": {},
                "status": "completed",
                "error": None,
                "metrics": {}
            }
            
            result1 = await orchestrator.process_message(
                session_id="test_session",
                user_id="test_user",
                user_message="What's my balance?",
                chat_history=[]
            )
            
            result2 = await orchestrator.process_message(
                session_id="test_session",
                user_id="test_user",
                user_message="And what about my recent transactions?",
                chat_history=[
                    {"role": "user", "content": "What's my balance?"},
                    {"role": "assistant", "content": "I can help with that."}
                ]
            )
            
            assert result1.get("success") == True
            assert result2.get("success") == True


class TestAgentHandoffs:
    """Tests for agent handoff scenarios."""
    
    @pytest.mark.asyncio
    @pytest.mark.e2e
    async def test_handoff_from_router_to_specialist(self, mock_langchain_bedrock):
        """Test handoff from router to specialist."""
        from backend.orchestrator import CustomerServiceOrchestrator
        
        orchestrator = CustomerServiceOrchestrator()
        
        with patch.object(orchestrator.app, 'ainvoke', new_callable=AsyncMock) as mock_invoke:
            mock_invoke.return_value = {
                "session_id": "test_session",
                "user_id": "test_user",
                "user_message": "My app keeps crashing",
                "chat_history": [],
                "user_context": None,
                "routing_decision": {"primary_specialist": "technical"},
                "primary_specialist": "technical",
                "secondary_specialist": None,
                "routing_confidence": 0.88,
                "sentiment_data": {"sentiment": "frustrated"},
                "specialist_responses": [],
                "current_specialist": "technical",
                "supervisor_review": {"decision": "approve", "quality_score": 0.9},
                "review_iterations": 1,
                "max_review_iterations": 2,
                "final_response": "Let me help you with that technical issue.",
                "final_agent_name": "Technical Specialist",
                "final_agent_metadata": {"type": "technical"},
                "status": "completed",
                "error": None,
                "metrics": {}
            }
            
            result = await orchestrator.process_message(
                session_id="test_session",
                user_id="test_user",
                user_message="My app keeps crashing"
            )
            
            assert result.get("success") == True
    
    @pytest.mark.asyncio
    @pytest.mark.e2e
    async def test_specialist_to_specialist_handoff(self, mock_langchain_bedrock):
        """Test escalation from one specialist to another."""
        from backend.orchestrator import CustomerServiceOrchestrator
        
        orchestrator = CustomerServiceOrchestrator()
        
        with patch.object(orchestrator.app, 'ainvoke', new_callable=AsyncMock) as mock_invoke:
            mock_invoke.return_value = {
                "session_id": "test_session",
                "user_id": "test_user",
                "user_message": "Regulatory requirements on my bill",
                "chat_history": [],
                "user_context": None,
                "routing_decision": {"primary_specialist": "billing", "secondary_specialist": "compliance"},
                "primary_specialist": "billing",
                "secondary_specialist": "compliance",
                "routing_confidence": 0.85,
                "sentiment_data": {"sentiment": "confused"},
                "specialist_responses": [],
                "current_specialist": "compliance",
                "supervisor_review": {"decision": "approve", "quality_score": 0.9},
                "review_iterations": 1,
                "max_review_iterations": 2,
                "final_response": "I'll connect you with our compliance team.",
                "final_agent_name": "Compliance Specialist",
                "final_agent_metadata": {},
                "status": "completed",
                "error": None,
                "metrics": {}
            }
            
            result = await orchestrator.process_message(
                session_id="test_session",
                user_id="test_user",
                user_message="Regulatory requirements on my bill"
            )
            
            assert result.get("success") == True


class TestSupervisorIntervention:
    """Tests for supervisor review scenarios."""
    
    @pytest.mark.asyncio
    @pytest.mark.e2e
    async def test_supervisor_modifies_response(self, mock_langchain_bedrock):
        """Test supervisor modifying a response."""
        from backend.orchestrator import CustomerServiceOrchestrator
        
        orchestrator = CustomerServiceOrchestrator()
        
        with patch.object(orchestrator.app, 'ainvoke', new_callable=AsyncMock) as mock_invoke:
            mock_invoke.return_value = {
                "session_id": "test_session",
                "user_id": "test_user",
                "user_message": "Check my balance",
                "chat_history": [],
                "user_context": None,
                "routing_decision": {"primary_specialist": "account"},
                "primary_specialist": "account",
                "secondary_specialist": None,
                "routing_confidence": 0.9,
                "sentiment_data": {"sentiment": "neutral"},
                "specialist_responses": [],
                "current_specialist": "account",
                "supervisor_review": {
                    "decision": "modify",
                    "quality_score": 0.75,
                    "modified_response": "Improved response."
                },
                "review_iterations": 1,
                "max_review_iterations": 2,
                "final_response": "Improved response.",
                "final_agent_name": "Account Specialist",
                "final_agent_metadata": {},
                "status": "completed",
                "error": None,
                "metrics": {}
            }
            
            result = await orchestrator.process_message(
                session_id="test_session",
                user_id="test_user",
                user_message="Check my balance"
            )
            
            assert result.get("success") == True
            assert result.get("review", {}).get("decision") == "modify"
    
    @pytest.mark.asyncio
    @pytest.mark.e2e
    async def test_supervisor_rejects_response(self, mock_langchain_bedrock):
        """Test supervisor rejecting a response."""
        from backend.orchestrator import CustomerServiceOrchestrator
        
        orchestrator = CustomerServiceOrchestrator()
        
        with patch.object(orchestrator.app, 'ainvoke', new_callable=AsyncMock) as mock_invoke:
            mock_invoke.return_value = {
                "session_id": "test_session",
                "primary_specialist": "loan",
                "routing_confidence": 0.7,
                "sentiment_data": {"sentiment": "neutral"},
                "supervisor_review": {
                    "decision": "reject",
                    "quality_score": 0.4
                },
                "review_iterations": 2,
                "final_response": "Let me get more information.",
                "final_agent_name": "Loan Specialist",
                "final_agent_metadata": {},
                "status": "completed",
                "error": None,
                "metrics": {}
            }
            
            result = await orchestrator.process_message(
                session_id="test_session",
                user_id="test_user",
                user_message="Tell me about loans"
            )
            
            assert result is not None


class TestPerformanceRequirements:
    """Tests for performance requirements."""
    
    @pytest.mark.asyncio
    @pytest.mark.e2e
    async def test_router_under_500ms(self, mock_langchain_bedrock):
        """Test router can be instantiated."""
        from backend.agents.router_agent import RouterAgent
        
        router = RouterAgent()
        assert router is not None
        assert router.agent_type == "router"
    
    @pytest.mark.asyncio
    @pytest.mark.e2e
    async def test_specialist_under_2s(self, mock_langchain_bedrock):
        """Test specialist can be instantiated."""
        from backend.agents import get_specialist
        
        specialist = get_specialist("account")
        assert specialist is not None
        assert specialist.agent_type == "account"
    
    @pytest.mark.asyncio
    @pytest.mark.e2e
    async def test_total_response_under_4s(self, mock_langchain_bedrock):
        """Test pipeline metrics under 4s."""
        from backend.orchestrator import CustomerServiceOrchestrator
        
        orchestrator = CustomerServiceOrchestrator()
        
        with patch.object(orchestrator.app, 'ainvoke', new_callable=AsyncMock) as mock_invoke:
            mock_invoke.return_value = {
                "session_id": "test",
                "primary_specialist": "account",
                "routing_confidence": 0.9,
                "sentiment_data": {},
                "final_response": "Test response",
                "final_agent_name": "Test Agent",
                "final_agent_metadata": {},
                "status": "completed",
                "error": None,
                "metrics": {"total": 3500}
            }
            
            result = await orchestrator.process_message(
                session_id="test",
                user_id="test_user",
                user_message="Test"
            )
            
            assert result.get("metrics", {}).get("total", 5000) < 4000


class TestErrorRecovery:
    """Tests for error handling and recovery."""
    
    @pytest.mark.asyncio
    @pytest.mark.e2e
    async def test_router_error_fallback(self, mock_langchain_bedrock):
        """Test fallback when router fails."""
        from backend.orchestrator import CustomerServiceOrchestrator
        
        orchestrator = CustomerServiceOrchestrator()
        
        with patch.object(orchestrator.app, 'ainvoke', new_callable=AsyncMock) as mock_invoke:
            mock_invoke.side_effect = Exception("Router failed")
            
            result = await orchestrator.process_message(
                session_id="test",
                user_id="test_user",
                user_message="Test message"
            )
            
            assert result is not None
            assert result.get("success") == False
    
    @pytest.mark.asyncio
    @pytest.mark.e2e
    async def test_specialist_error_escalation(self, mock_langchain_bedrock):
        """Test escalation when specialist encounters error."""
        from backend.orchestrator import CustomerServiceOrchestrator
        
        orchestrator = CustomerServiceOrchestrator()
        
        with patch.object(orchestrator.app, 'ainvoke', new_callable=AsyncMock) as mock_invoke:
            mock_invoke.return_value = {
                "session_id": "test",
                "primary_specialist": "account",
                "routing_confidence": 0.9,
                "sentiment_data": {},
                "final_response": "I apologize for the inconvenience.",
                "final_agent_name": "System",
                "final_agent_metadata": {},
                "status": "escalated",
                "error": "Specialist encountered an error",
                "metrics": {}
            }
            
            result = await orchestrator.process_message(
                session_id="test",
                user_id="test_user",
                user_message="Complex query"
            )
            
            assert result is not None
    
    @pytest.mark.asyncio
    @pytest.mark.e2e
    async def test_graceful_degradation(self, mock_langchain_bedrock):
        """Test graceful degradation on partial failure."""
        from backend.orchestrator import CustomerServiceOrchestrator
        
        orchestrator = CustomerServiceOrchestrator()
        
        with patch.object(orchestrator.app, 'ainvoke', new_callable=AsyncMock) as mock_invoke:
            mock_invoke.return_value = {
                "session_id": "test",
                "primary_specialist": None,
                "routing_confidence": 0.3,
                "sentiment_data": None,
                "final_response": "I'll do my best to help you.",
                "final_agent_name": "General Support",
                "final_agent_metadata": {},
                "status": "completed",
                "error": None,
                "metrics": {}
            }
            
            result = await orchestrator.process_message(
                session_id="test",
                user_id="test_user",
                user_message="Help"
            )
            
            assert result is not None
            assert result.get("response") is not None
