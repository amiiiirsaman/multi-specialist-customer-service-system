"""
Unit tests for service layer components.
"""
import pytest
from unittest.mock import MagicMock, patch, AsyncMock
from datetime import datetime
import json


class TestSessionManager:
    """Tests for SessionManager service."""
    
    def test_session_manager_import(self):
        """Test SessionManager can be imported."""
        from backend.services.session_manager import SessionManager
        assert SessionManager is not None


class TestWebSocketManager:
    """Tests for WebSocketManager service."""
    
    @pytest.fixture
    def ws_manager(self):
        """Create a WebSocket manager instance."""
        from backend.services.websocket_manager import WebSocketManager
        return WebSocketManager()
    
    @pytest.mark.asyncio
    async def test_connect_client(self, ws_manager):
        """Test connecting a WebSocket client."""
        mock_websocket = MagicMock()
        mock_websocket.accept = AsyncMock()
        
        # connect requires session_id, user_id and websocket
        result = await ws_manager.connect(mock_websocket, "session_123", "user_456")
        
        mock_websocket.accept.assert_called_once()
    
    @pytest.mark.asyncio
    async def test_disconnect_client(self, ws_manager):
        """Test disconnecting a WebSocket client."""
        mock_websocket = MagicMock()
        mock_websocket.accept = AsyncMock()
        mock_websocket.close = AsyncMock()
        
        # Connect first
        await ws_manager.connect(mock_websocket, "session_123", "user_456")
        
        # Then disconnect
        await ws_manager.disconnect("session_123")
        
        # Should not raise
    
    @pytest.mark.asyncio
    async def test_send_message_to_session(self, ws_manager):
        """Test sending message to a connected session."""
        from starlette.websockets import WebSocketState
        
        mock_websocket = MagicMock()
        mock_websocket.accept = AsyncMock()
        mock_websocket.send_json = AsyncMock()
        # Important: set client_state to CONNECTED so send_personal_message works
        mock_websocket.client_state = WebSocketState.CONNECTED
        
        # Connect
        await ws_manager.connect(mock_websocket, "session_123", "user_456")
        
        # Send message using send_personal_message
        await ws_manager.send_personal_message(
            "session_123",
            {
                "type": "message",
                "content": "Test message",
                "sender": "agent"
            }
        )
        
        # Connection should have had send_json called (once for connect confirmation, once for our message)
        assert mock_websocket.send_json.call_count >= 2
    
    @pytest.mark.asyncio
    async def test_send_typing_indicator(self, ws_manager):
        """Test sending typing indicator."""
        from starlette.websockets import WebSocketState
        
        mock_websocket = MagicMock()
        mock_websocket.accept = AsyncMock()
        mock_websocket.send_json = AsyncMock()
        mock_websocket.client_state = WebSocketState.CONNECTED
        
        await ws_manager.connect(mock_websocket, "session_123", "user_456")
        
        await ws_manager.send_typing_indicator("session_123", "Account Specialist", True)
        
        # Should have sent typing indicator
        assert mock_websocket.send_json.call_count >= 2
    
    @pytest.mark.asyncio
    async def test_send_handoff_notification(self, ws_manager):
        """Test sending handoff notification."""
        from starlette.websockets import WebSocketState
        
        mock_websocket = MagicMock()
        mock_websocket.accept = AsyncMock()
        mock_websocket.send_json = AsyncMock()
        mock_websocket.client_state = WebSocketState.CONNECTED
        
        await ws_manager.connect(mock_websocket, "session_123", "user_456")
        
        await ws_manager.send_handoff_notification(
            "session_123",
            "Router Agent",
            "Account Specialist",
            "Account inquiry detected"
        )
        
        # Should have sent handoff notification
        assert mock_websocket.send_json.call_count >= 2
    
    @pytest.mark.asyncio
    async def test_broadcast_to_nonexistent_session(self, ws_manager):
        """Test broadcasting to non-existent session."""
        # Should not raise error - send_personal_message handles missing sessions
        await ws_manager.send_personal_message("nonexistent", {"type": "test"})


class TestKnowledgeBaseService:
    """Tests for KnowledgeBase service."""
    
    def test_knowledge_base_import(self):
        """Test KnowledgeBaseService can be imported."""
        from backend.services.knowledge_base import KnowledgeBaseService
        assert KnowledgeBaseService is not None
    
    def test_knowledge_base_creation(self, mock_settings):
        """Test KnowledgeBaseService can be instantiated."""
        with patch('backend.services.knowledge_base.QdrantClient'), \
             patch('backend.services.knowledge_base.boto3'):
            from backend.services.knowledge_base import KnowledgeBaseService
            service = KnowledgeBaseService()
            assert service is not None
    
    @pytest.mark.asyncio
    async def test_knowledge_base_connect(self, mock_settings):
        """Test KnowledgeBaseService connection."""
        with patch('backend.services.knowledge_base.QdrantClient') as mock_qdrant, \
             patch('backend.services.knowledge_base.boto3') as mock_boto:
            
            mock_qdrant_instance = MagicMock()
            mock_qdrant_instance.get_collections = MagicMock(return_value=MagicMock(collections=[]))
            mock_qdrant_instance.create_collection = MagicMock()
            mock_qdrant.return_value = mock_qdrant_instance
            
            from backend.services.knowledge_base import KnowledgeBaseService
            service = KnowledgeBaseService()
            
            # Should not raise
            await service.connect()


class TestServiceIntegration:
    """Integration tests for services."""
    
    def test_all_services_importable(self):
        """Test all service modules can be imported."""
        from backend.services import session_manager
        from backend.services import websocket_manager
        from backend.services import knowledge_base
        
        assert session_manager is not None
        assert websocket_manager is not None
        assert knowledge_base is not None


class TestConnectionInfo:
    """Tests for WebSocket ConnectionInfo dataclass."""
    
    def test_connection_info_creation(self):
        """Test ConnectionInfo can be created."""
        from backend.services.websocket_manager import ConnectionInfo
        
        mock_ws = MagicMock()
        info = ConnectionInfo(
            websocket=mock_ws,
            session_id="session_123",
            user_id="user_456"
        )
        
        assert info.session_id == "session_123"
        assert info.user_id == "user_456"
        assert info.websocket == mock_ws
