"""
Unit tests for the Base Agent implementation.
Tests the core functionality shared by all agents using RouterAgent as concrete example.
"""
import pytest
from unittest.mock import MagicMock, patch, AsyncMock
import json
import time


class TestBaseBedrockAgent:
    """Tests for BaseBedrockAgent class using concrete implementation."""
    
    @pytest.fixture
    def router_agent(self, mock_langchain_bedrock):
        """Create a router agent instance for testing base functionality."""
        from backend.agents.router_agent import RouterAgent
        return RouterAgent()
    
    def test_agent_initialization(self, router_agent):
        """Test agent initializes with correct attributes."""
        assert router_agent.agent_type == "router"
        assert router_agent.llm is not None
    
    def test_agent_has_metadata(self, router_agent):
        """Test agent has proper metadata from config."""
        assert hasattr(router_agent, 'metadata')
        assert 'name' in router_agent.metadata
        assert 'color' in router_agent.metadata
        assert 'avatar' in router_agent.metadata
    
    def test_agent_has_system_prompt(self, router_agent):
        """Test agent has system prompt defined."""
        prompt = router_agent._get_system_prompt()
        assert prompt is not None
        assert len(prompt) > 0
    
    def test_agent_has_prompt_template(self, router_agent):
        """Test agent has prompt template."""
        assert hasattr(router_agent, 'prompt')
        assert router_agent.prompt is not None


class TestJsonOutputAgent:
    """Tests for JsonOutputAgent class."""
    
    @pytest.fixture
    def json_agent(self, mock_langchain_bedrock):
        """Create a router agent (which uses JSON output) for testing."""
        from backend.agents.router_agent import RouterAgent
        return RouterAgent()
    
    def test_json_agent_has_schema(self, json_agent):
        """Test JSON agent has output schema."""
        assert json_agent.output_schema is not None
        # Schema is a dict with field descriptions
        assert isinstance(json_agent.output_schema, dict)
    
    def test_json_agent_has_parser(self, json_agent):
        """Test JSON agent has JSON parser."""
        assert hasattr(json_agent, 'json_parser')


class TestAgentMetadata:
    """Tests for agent metadata from config."""
    
    def test_all_agents_have_metadata(self):
        """Test all agent types have metadata defined."""
        from config import AGENT_METADATA
        
        expected_agents = [
            "router", "sentiment", "supervisor", "account", 
            "transaction", "fraud", "investment", "loan",
            "insurance", "technical", "billing", "compliance"
        ]
        
        for agent in expected_agents:
            assert agent in AGENT_METADATA
            meta = AGENT_METADATA[agent]
            assert "name" in meta
            assert "role" in meta
            assert "color" in meta
            assert "avatar" in meta
    
    def test_metadata_colors_valid(self):
        """Test metadata colors are valid hex codes."""
        from config import AGENT_METADATA
        
        for agent_type, meta in AGENT_METADATA.items():
            color = meta.get("color", "")
            assert color.startswith("#")
            assert len(color) == 7  # #RRGGBB


class TestAgentResponseDataclass:
    """Tests for AgentResponse dataclass."""
    
    def test_agent_response_creation(self):
        """Test AgentResponse can be created."""
        from backend.agents.base_agent import AgentResponse
        
        response = AgentResponse(
            content="Test response",
            agent_name="Test Agent",
            agent_role="Test Role",
            agent_color="#3B82F6",
            agent_avatar="🤖"
        )
        
        assert response.content == "Test response"
        assert response.agent_name == "Test Agent"
    
    def test_agent_response_with_metadata(self):
        """Test AgentResponse with metadata."""
        from backend.agents.base_agent import AgentResponse
        
        response = AgentResponse(
            content="Test",
            agent_name="Test",
            agent_role="Role",
            agent_color="#000",
            agent_avatar="🤖",
            metadata={"key": "value"},
            tools_used=["tool1"],
            duration_ms=100
        )
        
        assert response.metadata == {"key": "value"}
        assert response.tools_used == ["tool1"]
        assert response.duration_ms == 100


class TestAgentImports:
    """Tests for agent module imports."""
    
    def test_agents_init_exports(self, mock_langchain_bedrock):
        """Test agents __init__ exports expected functions."""
        from backend.agents import (
            get_router_agent,
            get_sentiment_agent,
            get_supervisor_agent,
            get_specialist
        )
        
        assert callable(get_router_agent)
        assert callable(get_sentiment_agent)
        assert callable(get_supervisor_agent)
        assert callable(get_specialist)
    
    def test_get_specialist_returns_correct_types(self, mock_langchain_bedrock):
        """Test get_specialist returns correct specialist types."""
        from backend.agents import get_specialist
        
        # Test getting different specialists
        account = get_specialist("account")
        assert account is not None
        assert account.agent_type == "account"
        
        transaction = get_specialist("transaction")
        assert transaction.agent_type == "transaction"
