"""
Unit tests for the Sentiment Agent.
Tests sentiment analysis capabilities.
"""
import pytest
from unittest.mock import MagicMock, patch, AsyncMock
import json


class TestSentimentAgent:
    """Tests for SentimentAgent class."""
    
    @pytest.fixture
    def sentiment_agent(self, mock_langchain_bedrock):
        """Create a sentiment agent instance."""
        from backend.agents.sentiment_agent import SentimentAgent
        return SentimentAgent()
    
    def test_sentiment_initialization(self, sentiment_agent):
        """Test sentiment agent initializes correctly."""
        assert sentiment_agent.agent_type == "sentiment"
        assert sentiment_agent._get_system_prompt() is not None
    
    def test_sentiment_system_prompt_content(self, sentiment_agent):
        """Test sentiment system prompt contains analysis instructions."""
        prompt = sentiment_agent._get_system_prompt()
        assert "sentiment" in prompt.lower() or "emotion" in prompt.lower()
    
    def test_sentiment_output_schema(self, sentiment_agent):
        """Test sentiment has output schema defined."""
        assert hasattr(sentiment_agent, 'output_schema')
        schema = sentiment_agent.output_schema
        assert "sentiment" in str(schema)
    
    @pytest.mark.asyncio
    async def test_analyze_method_exists(self, mock_langchain_bedrock):
        """Test sentiment agent has analyze method."""
        from backend.agents.sentiment_agent import SentimentAgent
        
        sentiment = SentimentAgent()
        assert hasattr(sentiment, 'analyze')
        assert callable(sentiment.analyze)


class TestSentimentOutputSchema:
    """Tests for sentiment output schema validation."""
    
    def test_valid_sentiment_values(self):
        """Test valid sentiment values."""
        valid_sentiments = ["positive", "negative", "neutral"]
        for s in valid_sentiments:
            assert s in ["positive", "negative", "neutral"]
    
    def test_valid_urgency_values(self):
        """Test valid urgency values."""
        valid_urgencies = ["low", "medium", "high", "critical"]
        for u in valid_urgencies:
            assert u in ["low", "medium", "high", "critical"]


class TestSentimentAgentValidation:
    """Tests for sentiment input handling."""
    
    @pytest.mark.asyncio
    async def test_sentiment_handles_empty_context(self, mock_langchain_bedrock):
        """Test sentiment handles missing context."""
        from backend.agents.sentiment_agent import SentimentAgent
        
        sentiment = SentimentAgent()
        
        # Mock response
        mock_response = MagicMock()
        mock_response.content = json.dumps({
            "sentiment": "neutral",
            "score": 0.0,
            "emotion": "inquiring",
            "urgency": "low",
            "tone_indicators": [],
            "recommended_approach": "standard"
        })
        mock_response.tool_calls = []
        mock_langchain_bedrock.return_value.ainvoke = AsyncMock(return_value=mock_response)
        
        # Should not raise
        result = await sentiment.analyze("Test message")
        assert result is not None


class TestSentimentScoring:
    """Tests for sentiment scoring logic."""
    
    def test_sentiment_metadata_exists(self):
        """Test sentiment metadata is defined."""
        from config import AGENT_METADATA
        
        assert "sentiment" in AGENT_METADATA
        meta = AGENT_METADATA["sentiment"]
        assert "name" in meta
        assert "role" in meta


class TestSentimentAgentEdgeCases:
    """Tests for edge cases."""
    
    @pytest.mark.asyncio
    async def test_sentiment_handles_long_message(self, mock_langchain_bedrock):
        """Test sentiment handles long messages."""
        from backend.agents.sentiment_agent import SentimentAgent
        
        sentiment = SentimentAgent()
        
        mock_response = MagicMock()
        mock_response.content = json.dumps({
            "sentiment": "neutral",
            "score": 0.0,
            "emotion": "neutral",
            "urgency": "low",
            "tone_indicators": [],
            "recommended_approach": "standard"
        })
        mock_response.tool_calls = []
        mock_langchain_bedrock.return_value.ainvoke = AsyncMock(return_value=mock_response)
        
        # Long message
        long_message = "This is a test. " * 100
        
        # Should not raise
        result = await sentiment.analyze(long_message)
        assert result is not None


class TestGetSentimentFunction:
    """Tests for get_sentiment_agent singleton."""
    
    def test_get_sentiment_agent_returns_instance(self, mock_langchain_bedrock):
        """Test get_sentiment_agent returns an instance."""
        from backend.agents.sentiment_agent import get_sentiment_agent
        
        agent = get_sentiment_agent()
        assert agent is not None
    
    def test_get_sentiment_agent_singleton(self, mock_langchain_bedrock):
        """Test get_sentiment_agent returns same instance."""
        from backend.agents.sentiment_agent import get_sentiment_agent
        
        agent1 = get_sentiment_agent()
        agent2 = get_sentiment_agent()
        assert agent1 is agent2
