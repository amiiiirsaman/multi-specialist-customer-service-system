"""
Unit tests for API schemas.
Tests Pydantic models for request/response validation.
"""
import pytest
from datetime import datetime


class TestAppConfiguration:
    """Tests for schema imports."""
    
    def test_schemas_importable(self):
        """Test schemas can be imported."""
        from backend.schemas import (
            SessionStartRequest,
            SessionStartResponse,
            UserMessageRequest,
            MessageResponse,
        )
        assert SessionStartRequest is not None
    
    def test_session_start_request_schema(self):
        """Test SessionStartRequest has expected fields."""
        from backend.schemas import SessionStartRequest
        
        # Check schema fields
        schema = SessionStartRequest.model_json_schema()
        properties = schema.get("properties", {})
        
        assert "user_id" in properties
        assert "user_name" in properties
        assert "channel" in properties
    
    def test_user_message_request_schema(self):
        """Test UserMessageRequest has expected fields."""
        from backend.schemas import UserMessageRequest
        
        schema = UserMessageRequest.model_json_schema()
        properties = schema.get("properties", {})
        
        assert "text" in properties


class TestResponseModels:
    """Tests for API response models."""
    
    def test_message_response_creation(self):
        """Test MessageResponse can be created."""
        from backend.schemas import MessageResponse, AgentMetadata
        
        response = MessageResponse(
            message_id="msg_123",
            session_id="session_456",
            agent_name="Account Specialist",
            agent_metadata=AgentMetadata(
                type="account",
                name="Account Specialist",
                role="Account Management",
                color="#3B82F6",
                avatar="👤"
            ),
            content="I can help you with that.",
            timestamp=datetime.utcnow()
        )
        
        assert response.message_id == "msg_123"
        assert response.content == "I can help you with that."
    
    def test_session_start_response_creation(self):
        """Test SessionStartResponse can be created."""
        from backend.schemas import SessionStartResponse
        
        response = SessionStartResponse(
            session_id="session_123",
            token="jwt_token_here",
            expires_in=3600,
            websocket_url="ws://localhost:8000/ws/session_123"
        )
        
        assert response.session_id == "session_123"
        assert response.token == "jwt_token_here"


class TestChannelValidation:
    """Tests for channel validation."""
    
    def test_valid_channels(self):
        """Test valid channel values are accepted."""
        from backend.schemas import SessionStartRequest, ChannelType
        
        valid_channels = [ChannelType.WEB, ChannelType.MOBILE, ChannelType.API]
        
        for channel in valid_channels:
            request = SessionStartRequest(
                user_id="user_123",
                user_name="Test User",
                channel=channel
            )
            assert request.channel == channel


class TestAgentMetadataResponse:
    """Tests for agent metadata response model."""
    
    def test_agent_metadata_model(self):
        """Test AgentMetadata model creation."""
        from backend.schemas import AgentMetadata
        
        metadata = AgentMetadata(
            type="account",
            name="Account Specialist",
            role="Account Management",
            color="#3B82F6",
            avatar="👤"
        )
        
        assert metadata.type == "account"
        assert metadata.name == "Account Specialist"


class TestEnums:
    """Tests for schema enums."""
    
    def test_channel_type_values(self):
        """Test ChannelType enum values."""
        from backend.schemas import ChannelType
        
        assert ChannelType.WEB.value == "web"
        assert ChannelType.MOBILE.value == "mobile"
        assert ChannelType.API.value == "api"
    
    def test_sender_type_values(self):
        """Test SenderType enum values."""
        from backend.schemas import SenderType
        
        assert SenderType.USER.value == "user"
        assert SenderType.AGENT.value == "agent"
        assert SenderType.SYSTEM.value == "system"
    
    def test_session_status_values(self):
        """Test SessionStatus enum values."""
        from backend.schemas import SessionStatus
        
        assert SessionStatus.ACTIVE.value == "active"
        assert SessionStatus.ENDED.value == "ended"


class TestSentimentData:
    """Tests for SentimentData model."""
    
    def test_sentiment_data_creation(self):
        """Test SentimentData can be created."""
        from backend.schemas import SentimentData
        
        sentiment = SentimentData(
            sentiment="positive",
            score=0.8,
            emotion="happy",
            urgency="low"
        )
        
        assert sentiment.sentiment == "positive"
        assert sentiment.score == 0.8


class TestWebSocketSchemas:
    """Tests for WebSocket event schemas."""
    
    def test_ws_user_message_schema(self):
        """Test WSUserMessage schema."""
        from backend.schemas import WSUserMessage
        
        msg = WSUserMessage(text="Hello, I need help")
        assert msg.event == "user_message"
        assert msg.text == "Hello, I need help"
    
    def test_ws_user_typing_schema(self):
        """Test WSUserTyping schema."""
        from backend.schemas import WSUserTyping
        
        typing = WSUserTyping(is_typing=True)
        assert typing.event == "user_typing"
        assert typing.is_typing is True
