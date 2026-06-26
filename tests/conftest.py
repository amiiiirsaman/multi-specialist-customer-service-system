"""
Pytest fixtures for testing the Multi-Specialist Customer Service System.
"""
import os
import sys
import json
import asyncio
from datetime import datetime
from unittest.mock import AsyncMock, MagicMock, patch
from typing import Generator, AsyncGenerator

import pytest
from httpx import AsyncClient, ASGITransport
import fakeredis

# fakeredis >= 2.x uses different import path
try:
    import fakeredis.aioredis as fake_aioredis
except ImportError:
    # fakeredis 2.x built-in async support
    fake_aioredis = fakeredis

# Add backend to path
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', 'backend'))


@pytest.fixture(scope="session")
def event_loop():
    """Create an event loop for async tests."""
    loop = asyncio.get_event_loop_policy().new_event_loop()
    yield loop
    loop.close()


@pytest.fixture
def mock_settings():
    """Mock application settings."""
    from backend.config import Settings
    
    return Settings(
        APP_NAME="Test Customer Service",
        DEBUG=True,
        AWS_ACCESS_KEY_ID="test-key",
        AWS_SECRET_ACCESS_KEY="test-secret",
        AWS_DEFAULT_REGION="us-east-1",
        BEDROCK_MODEL_ID="amazon.nova-pro-v1:0",
        POSTGRES_HOST="localhost",
        POSTGRES_PORT=5432,
        POSTGRES_USER="test",
        POSTGRES_PASSWORD="test",
        POSTGRES_DB="test_db",
        REDIS_HOST="localhost",
        REDIS_PORT=6379,
        QDRANT_HOST="localhost",
        QDRANT_PORT=6333,
    )


@pytest.fixture
def mock_redis():
    """Create a fake Redis client for testing."""
    return fakeredis.FakeAsyncRedis()


@pytest.fixture
def mock_bedrock_response():
    """Mock response from AWS Bedrock."""
    return {
        "output": {
            "message": {
                "content": [
                    {"text": "This is a test response from the AI agent."}
                ]
            }
        },
        "stopReason": "end_turn",
        "usage": {
            "inputTokens": 100,
            "outputTokens": 50
        }
    }


@pytest.fixture
def mock_router_response():
    """Mock response from Router Agent."""
    return {
        "primary_specialist": "account_specialist",
        "secondary_specialist": "technical_specialist",
        "confidence": 0.92,
        "reasoning": "Query is about account access issues which may have technical components."
    }


@pytest.fixture
def mock_sentiment_response():
    """Mock response from Sentiment Agent."""
    return {
        "sentiment": "negative",
        "score": -0.7,
        "emotion": "frustrated",
        "urgency": "high",
        "tone_indicators": ["urgent", "repeated issue"],
        "recommended_approach": "empathetic, solution-focused"
    }


@pytest.fixture
def mock_specialist_response():
    """Mock response from Specialist Agent."""
    return {
        "response": "I understand you're having trouble accessing your account. Let me help you resolve this.",
        "actions_taken": ["verified_account", "checked_login_history"],
        "follow_up_needed": True,
        "confidence": 0.88
    }


@pytest.fixture
def mock_supervisor_response():
    """Mock response from Supervisor Agent."""
    return {
        "decision": "approve",
        "modified_response": None,
        "quality_score": 0.95,
        "reasoning": "Response addresses customer concern appropriately."
    }


@pytest.fixture
def sample_user_message():
    """Sample user message for testing."""
    return {
        "text": "I can't log into my account and I need to check my balance urgently.",
        "timestamp": datetime.utcnow().isoformat(),
        "metadata": {
            "channel": "web",
            "user_id": "test_user_123"
        }
    }


@pytest.fixture
def sample_session():
    """Sample session data for testing."""
    return {
        "session_id": "test_session_abc123",
        "user_id": "test_user_123",
        "user_name": "Test User",
        "channel": "web",
        "started_at": datetime.utcnow().isoformat(),
        "status": "active"
    }


@pytest.fixture
def mock_bedrock_client():
    """Mock AWS Bedrock client."""
    client = MagicMock()
    client.converse = MagicMock(return_value={
        "output": {
            "message": {
                "content": [{"text": "Test response"}]
            }
        },
        "stopReason": "end_turn"
    })
    return client


@pytest.fixture
def mock_langchain_bedrock():
    """Mock LangChain Bedrock integration."""
    with patch('langchain_aws.ChatBedrockConverse') as mock:
        mock_instance = MagicMock()
        mock_instance.invoke = MagicMock(return_value=MagicMock(content="Test response"))
        mock.return_value = mock_instance
        yield mock


@pytest.fixture
def mock_qdrant_client():
    """Mock Qdrant vector store client."""
    client = MagicMock()
    client.search = AsyncMock(return_value=[
        MagicMock(
            id="doc1",
            score=0.95,
            payload={"text": "Sample knowledge base document", "metadata": {}}
        )
    ])
    client.upsert = AsyncMock(return_value=True)
    return client


@pytest.fixture
async def test_client(mock_settings, mock_redis, mock_langchain_bedrock):
    """Create async test client for FastAPI app."""
    with patch('backend.config.get_settings', return_value=mock_settings):
        with patch('backend.services.session_manager.redis', mock_redis):
            from backend.main import app
            
            async with AsyncClient(
                transport=ASGITransport(app=app),
                base_url="http://test"
            ) as client:
                yield client


@pytest.fixture
def agent_state():
    """Sample agent state for LangGraph testing."""
    return {
        "session_id": "test_session_123",
        "user_id": "test_user_456",
        "user_name": "Test User",
        "messages": [],
        "current_input": "I need help with my account",
        "sentiment": None,
        "router_decision": None,
        "specialist_response": None,
        "supervisor_review": None,
        "final_response": None,
        "handoffs": [],
        "error": None
    }


@pytest.fixture
def all_agent_types():
    """List of all agent types for parameterized testing."""
    return [
        "router",
        "sentiment",
        "account_specialist",
        "transaction_specialist",
        "fraud_specialist",
        "investment_specialist",
        "loan_specialist",
        "insurance_specialist",
        "technical_specialist",
        "billing_specialist",
        "compliance_specialist",
        "supervisor"
    ]
