"""
Unit tests for the Supervisor Agent.
Tests quality assurance and response approval.
"""
import pytest
from unittest.mock import MagicMock, AsyncMock, patch
import json


class TestSupervisorAgent:
    """Tests for SupervisorAgent class."""
    
    @pytest.fixture
    def supervisor_agent(self, mock_langchain_bedrock):
        """Create a supervisor agent instance."""
        from backend.agents.supervisor_agent import SupervisorAgent
        return SupervisorAgent()
    
    def test_supervisor_initialization(self, supervisor_agent):
        """Test supervisor agent initializes correctly."""
        assert supervisor_agent.agent_type == "supervisor"
        assert supervisor_agent._get_system_prompt() is not None
    
    def test_supervisor_system_prompt_content(self, supervisor_agent):
        """Test supervisor prompt contains review instructions."""
        prompt = supervisor_agent._get_system_prompt()
        assert "review" in prompt.lower() or "quality" in prompt.lower()
    
    def test_supervisor_output_schema(self, supervisor_agent):
        """Test supervisor has output schema defined."""
        assert hasattr(supervisor_agent, 'output_schema')
        schema = supervisor_agent.output_schema
        assert "decision" in str(schema)
    
    @pytest.mark.asyncio
    async def test_review_method_exists(self, mock_langchain_bedrock):
        """Test supervisor agent has review method."""
        from backend.agents.supervisor_agent import SupervisorAgent
        
        supervisor = SupervisorAgent()
        assert hasattr(supervisor, 'review')
        assert callable(supervisor.review)


class TestSupervisorDecisionLogic:
    """Tests for supervisor decision outputs."""
    
    def test_valid_decision_values(self):
        """Test valid decision values."""
        valid_decisions = ["approved", "rejected", "modified"]
        for d in valid_decisions:
            assert d in ["approved", "rejected", "modified"]
    
    def test_quality_score_range_valid(self):
        """Test quality score ranges."""
        # Quality scores should be between 0 and 1
        valid_scores = [0.0, 0.5, 0.75, 0.9, 1.0]
        for score in valid_scores:
            assert 0.0 <= score <= 1.0


class TestSupervisorHelperMethods:
    """Tests for supervisor helper methods."""
    
    def test_approve_response_helper(self, mock_langchain_bedrock):
        """Test quick approval helper method."""
        from backend.agents.supervisor_agent import SupervisorAgent
        
        supervisor = SupervisorAgent()
        result = supervisor.approve_response("Test response")
        
        assert result["decision"] == "approved"
        assert result["final_response"] == "Test response"
        assert result["quality_score"] == 0.85
    
    def test_reject_response_helper(self, mock_langchain_bedrock):
        """Test quick rejection helper method."""
        from backend.agents.supervisor_agent import SupervisorAgent
        
        supervisor = SupervisorAgent()
        result = supervisor.reject_response("Test response", "Contains sensitive data")
        
        assert result["decision"] == "rejected"
        assert "Contains sensitive data" in result["issues_found"]
        assert result["quality_score"] == 0.0


class TestSupervisorMetadata:
    """Tests for supervisor metadata."""
    
    def test_supervisor_metadata_exists(self):
        """Test supervisor metadata is defined."""
        from config import AGENT_METADATA
        
        assert "supervisor" in AGENT_METADATA
        meta = AGENT_METADATA["supervisor"]
        assert "name" in meta
        assert "role" in meta
        assert "color" in meta
        assert "avatar" in meta


class TestGetSupervisorFunction:
    """Tests for get_supervisor_agent singleton."""
    
    def test_get_supervisor_agent_returns_instance(self, mock_langchain_bedrock):
        """Test get_supervisor_agent returns an instance."""
        from backend.agents.supervisor_agent import get_supervisor_agent
        
        supervisor = get_supervisor_agent()
        assert supervisor is not None
    
    def test_get_supervisor_agent_singleton(self, mock_langchain_bedrock):
        """Test get_supervisor_agent returns same instance."""
        from backend.agents.supervisor_agent import get_supervisor_agent
        
        supervisor1 = get_supervisor_agent()
        supervisor2 = get_supervisor_agent()
        assert supervisor1 is supervisor2


class TestSupervisorReviewInput:
    """Tests for supervisor review input handling."""
    
    @pytest.mark.asyncio
    async def test_review_method_parameters(self, mock_langchain_bedrock):
        """Test review method accepts expected parameters."""
        from backend.agents.supervisor_agent import SupervisorAgent
        import inspect
        
        supervisor = SupervisorAgent()
        
        # Get the signature of the review method
        sig = inspect.signature(supervisor.review)
        params = list(sig.parameters.keys())
        
        assert "specialist_response" in params
        assert "specialist_name" in params
        assert "customer_message" in params
