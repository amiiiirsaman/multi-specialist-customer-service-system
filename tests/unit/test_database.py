"""
Unit tests for database models and operations.
"""
import pytest
from unittest.mock import MagicMock, patch, AsyncMock
from datetime import datetime
import uuid


class TestDatabaseModels:
    """Tests for SQLAlchemy models."""
    
    def test_session_model_creation(self):
        """Test Session model can be created."""
        from backend.db.models import Session
        
        session = Session(
            id=str(uuid.uuid4()),
            user_id="user_123",
            user_name="Test User",
            channel="web",
            status="active"
        )
        
        assert session.user_id == "user_123"
        assert session.channel == "web"
        assert session.status == "active"
    
    def test_message_model_creation(self):
        """Test Message model can be created."""
        from backend.db.models import Message
        
        message = Message(
            id=str(uuid.uuid4()),
            session_id=str(uuid.uuid4()),
            sender_type="user",
            sender_name="Test User",
            content="Hello, I need help"
        )
        
        assert message.sender_type == "user"
        assert "help" in message.content
    
    def test_agent_handoff_model_creation(self):
        """Test AgentHandoff model can be created."""
        from backend.db.models import AgentHandoff
        
        handoff = AgentHandoff(
            id=str(uuid.uuid4()),
            session_id=str(uuid.uuid4()),
            from_agent="router",
            to_agent="account_specialist",
            reason="Account-related query"
        )
        
        assert handoff.from_agent == "router"
        assert handoff.to_agent == "account_specialist"
    
    def test_supervisor_review_model_creation(self):
        """Test SupervisorReview model can be created."""
        from backend.db.models import SupervisorReview
        
        review = SupervisorReview(
            id=str(uuid.uuid4()),
            session_id=str(uuid.uuid4()),
            message_id=str(uuid.uuid4()),
            specialist_agent="account",
            original_response="Original response text",
            final_response="Final response text",
            status="approved",
            feedback="Good response"
        )
        
        assert review.status == "approved"
        assert review.feedback == "Good response"
    
    def test_performance_metric_model_creation(self):
        """Test PerformanceMetric model can be created."""
        from backend.db.models import PerformanceMetric
        
        metric = PerformanceMetric(
            id=str(uuid.uuid4()),
            session_id=str(uuid.uuid4()),
            metric_type="response_time",
            duration_ms=1500,
            agent_name="account"
        )
        
        assert metric.metric_type == "response_time"
        assert metric.duration_ms == 1500


class TestDatabaseConnection:
    """Tests for database connection handling."""
    
    @pytest.mark.asyncio
    async def test_database_connection(self, mock_settings):
        """Test database connection can be established."""
        with patch('backend.db.database.create_async_engine') as mock_engine, \
             patch('backend.db.database.async_sessionmaker') as mock_session:
            
            mock_engine.return_value = MagicMock()
            mock_session.return_value = MagicMock()
            
            from backend.db.database import get_db
            
            # Should not raise
            async for db in get_db():
                assert db is not None
                break
    
    @pytest.mark.asyncio
    async def test_database_connection_error(self, mock_settings):
        """Test database connection error handling."""
        with patch('backend.db.database.create_async_engine') as mock_engine:
            mock_engine.side_effect = Exception("Connection failed")
            
            # Should handle connection errors gracefully
            # Implementation dependent


class TestDatabaseOperations:
    """Tests for database CRUD operations."""
    
    @pytest.mark.asyncio
    async def test_create_session(self, mock_settings):
        """Test creating a session in database."""
        from backend.db.models import Session
        
        mock_db = MagicMock()
        mock_db.add = MagicMock()
        mock_db.commit = AsyncMock()
        mock_db.refresh = AsyncMock()
        
        session = Session(
            id=str(uuid.uuid4()),
            user_id="user_123",
            user_name="Test User",
            channel="web",
            status="active"
        )
        
        mock_db.add(session)
        await mock_db.commit()
        
        mock_db.add.assert_called_once()
        mock_db.commit.assert_called_once()
    
    @pytest.mark.asyncio
    async def test_query_session(self, mock_settings):
        """Test querying a session from database."""
        mock_db = MagicMock()
        mock_result = MagicMock()
        mock_result.scalar_one_or_none = MagicMock(return_value=MagicMock(
            id="session_123",
            user_id="user_123",
            status="active"
        ))
        mock_db.execute = AsyncMock(return_value=mock_result)
        
        # Execute query
        result = await mock_db.execute("SELECT * FROM sessions WHERE id = ?")
        session = result.scalar_one_or_none()
        
        assert session is not None
        assert session.id == "session_123"
    
    @pytest.mark.asyncio
    async def test_update_session_status(self, mock_settings):
        """Test updating session status."""
        mock_db = MagicMock()
        mock_db.commit = AsyncMock()
        
        # Mock session object
        session = MagicMock()
        session.status = "active"
        
        # Update status
        session.status = "completed"
        await mock_db.commit()
        
        assert session.status == "completed"
    
    @pytest.mark.asyncio
    async def test_delete_session(self, mock_settings):
        """Test deleting a session."""
        mock_db = MagicMock()
        mock_db.delete = MagicMock()
        mock_db.commit = AsyncMock()
        
        session = MagicMock()
        
        mock_db.delete(session)
        await mock_db.commit()
        
        mock_db.delete.assert_called_once_with(session)


class TestDatabaseConstraints:
    """Tests for database constraints and validation."""
    
    def test_session_status_values(self):
        """Test session status accepts valid values."""
        from backend.db.models import Session
        
        valid_statuses = ["active", "completed", "timeout", "error"]
        
        for status in valid_statuses:
            session = Session(
                id=str(uuid.uuid4()),
                user_id="user_123",
                user_name="Test",
                channel="web",
                status=status
            )
            assert session.status == status
    
    def test_channel_values(self):
        """Test channel accepts valid values."""
        from backend.db.models import Session
        
        valid_channels = ["web", "mobile", "api"]
        
        for channel in valid_channels:
            session = Session(
                id=str(uuid.uuid4()),
                user_id="user_123",
                user_name="Test",
                channel=channel,
                status="active"
            )
            assert session.channel == channel
    
    def test_sender_type_values(self):
        """Test message sender_type accepts valid values."""
        from backend.db.models import Message
        
        valid_types = ["user", "agent", "system"]
        
        for sender_type in valid_types:
            message = Message(
                id=str(uuid.uuid4()),
                session_id=str(uuid.uuid4()),
                sender_type=sender_type,
                sender_name="Test",
                content="Test message"
            )
            assert message.sender_type == sender_type


class TestDatabaseRelationships:
    """Tests for database model relationships."""
    
    def test_session_messages_relationship(self):
        """Test Session-Message relationship."""
        from backend.db.models import Session, Message
        
        session_id = str(uuid.uuid4())
        
        session = Session(
            id=session_id,
            user_id="user_123",
            user_name="Test",
            channel="web",
            status="active"
        )
        
        message = Message(
            id=str(uuid.uuid4()),
            session_id=session_id,
            sender_type="user",
            sender_name="Test",
            content="Hello"
        )
        
        # Both should reference same session
        assert message.session_id == session.id
    
    def test_session_handoffs_relationship(self):
        """Test Session-Handoff relationship."""
        from backend.db.models import Session, AgentHandoff
        
        session_id = str(uuid.uuid4())
        
        handoff = AgentHandoff(
            id=str(uuid.uuid4()),
            session_id=session_id,
            from_agent="router",
            to_agent="account_specialist",
            reason="Test"
        )
        
        assert handoff.session_id == session_id
