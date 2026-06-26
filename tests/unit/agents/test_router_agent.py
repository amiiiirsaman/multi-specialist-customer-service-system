"""
Unit tests for the Router Agent.
Tests routing decisions to appropriate specialists.
"""
import pytest
from unittest.mock import MagicMock, patch, AsyncMock
import json


class TestRouterAgent:
    """Tests for RouterAgent class."""
    
    @pytest.fixture
    def router_agent(self, mock_langchain_bedrock):
        """Create a router agent instance."""
        from backend.agents.router_agent import RouterAgent
        return RouterAgent()
    
    def test_router_initialization(self, router_agent):
        """Test router agent initializes correctly."""
        assert router_agent.agent_type == "router"
        assert router_agent._get_system_prompt() is not None
    
    def test_router_system_prompt_content(self, router_agent):
        """Test router system prompt contains routing instructions."""
        prompt = router_agent._get_system_prompt()
        assert "specialist" in prompt.lower() or "route" in prompt.lower()
    
    def test_router_output_schema(self, router_agent):
        """Test router has output schema defined."""
        assert hasattr(router_agent, 'output_schema')
        schema = router_agent.output_schema
        assert "primary_specialist" in str(schema)
    
    @pytest.mark.asyncio
    async def test_route_method_exists(self, mock_langchain_bedrock):
        """Test router agent has route method."""
        from backend.agents.router_agent import RouterAgent
        
        router = RouterAgent()
        assert hasattr(router, 'route')
        assert callable(router.route)


class TestRouterDecisions:
    """Tests for routing decision logic."""
    
    def test_valid_specialist_types(self):
        """Test valid specialist types from config."""
        from config import AGENT_METADATA
        
        valid_specialists = [
            "account", "transaction", "fraud", "investment",
            "loan", "insurance", "technical", "billing", "compliance"
        ]
        
        for specialist in valid_specialists:
            assert specialist in AGENT_METADATA
    
    def test_router_metadata_exists(self):
        """Test router metadata is defined."""
        from config import AGENT_METADATA
        
        assert "router" in AGENT_METADATA
        router_meta = AGENT_METADATA["router"]
        assert "name" in router_meta
        assert "role" in router_meta
        assert "color" in router_meta


class TestRouterAgentValidation:
    """Tests for router input validation."""
    
    @pytest.mark.asyncio
    async def test_router_handles_empty_chat_history(self, mock_langchain_bedrock):
        """Test router handles empty chat history."""
        from backend.agents.router_agent import RouterAgent
        
        router = RouterAgent()
        
        # Mock response for async invoke
        mock_response = MagicMock()
        mock_response.content = json.dumps({
            "primary_specialist": "account",
            "secondary_specialist": None,
            "confidence": 0.9,
            "reasoning": "Test"
        })
        mock_response.tool_calls = []
        mock_langchain_bedrock.return_value.ainvoke = AsyncMock(return_value=mock_response)
        
        # Should not raise with empty history
        result = await router.route("Test message", chat_history=[])
        assert result is not None


class TestRouterGetFunction:
    """Tests for get_router_agent singleton."""
    
    def test_get_router_agent_returns_instance(self, mock_langchain_bedrock):
        """Test get_router_agent returns an instance."""
        from backend.agents.router_agent import get_router_agent
        
        router = get_router_agent()
        assert router is not None
    
    def test_get_router_agent_singleton(self, mock_langchain_bedrock):
        """Test get_router_agent returns same instance."""
        from backend.agents.router_agent import get_router_agent
        
        router1 = get_router_agent()
        router2 = get_router_agent()
        assert router1 is router2
