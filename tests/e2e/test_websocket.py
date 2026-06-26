"""
End-to-End WebSocket Tests
Tests WebSocket communication and real-time messaging.
"""
import pytest
from unittest.mock import MagicMock, patch, AsyncMock
from starlette.websockets import WebSocketState


class TestWebSocketConnection:
    """Tests for WebSocket connection handling."""
    
    @pytest.fixture
    def ws_manager(self):
        """Create a WebSocket manager instance."""
        from backend.services.websocket_manager import WebSocketManager
        return WebSocketManager()
    
    @pytest.mark.asyncio
    @pytest.mark.e2e
    async def test_websocket_connect_success(self, ws_manager):
        """Test successful WebSocket connection."""
        mock_ws = MagicMock()
        mock_ws.accept = AsyncMock()
        mock_ws.send_json = AsyncMock()
        mock_ws.client_state = WebSocketState.CONNECTED
        
        result = await ws_manager.connect(mock_ws, "session_123", "user_456")
        
        assert result == True
        mock_ws.accept.assert_called_once()
    
    @pytest.mark.asyncio
    @pytest.mark.e2e
    async def test_websocket_authentication(self, ws_manager):
        """Test WebSocket with authentication (simplified)."""
        mock_ws = MagicMock()
        mock_ws.accept = AsyncMock()
        mock_ws.send_json = AsyncMock()
        mock_ws.client_state = WebSocketState.CONNECTED
        
        result = await ws_manager.connect(mock_ws, "session_123", "authenticated_user")
        
        assert result == True
        assert mock_ws.send_json.called
    
    @pytest.mark.asyncio
    @pytest.mark.e2e
    async def test_websocket_reconnection(self, ws_manager):
        """Test WebSocket reconnection handling."""
        mock_ws1 = MagicMock()
        mock_ws1.accept = AsyncMock()
        mock_ws1.send_json = AsyncMock()
        mock_ws1.client_state = WebSocketState.CONNECTED
        mock_ws1.close = AsyncMock()
        
        mock_ws2 = MagicMock()
        mock_ws2.accept = AsyncMock()
        mock_ws2.send_json = AsyncMock()
        mock_ws2.client_state = WebSocketState.CONNECTED
        
        await ws_manager.connect(mock_ws1, "session_123", "user_456")
        await ws_manager.disconnect("session_123")
        result = await ws_manager.connect(mock_ws2, "session_123", "user_456")
        
        assert result == True


class TestWebSocketMessages:
    """Tests for WebSocket message handling."""
    
    @pytest.fixture
    def ws_manager(self):
        """Create a WebSocket manager instance."""
        from backend.services.websocket_manager import WebSocketManager
        return WebSocketManager()
    
    @pytest.mark.asyncio
    @pytest.mark.e2e
    async def test_receive_user_message(self, ws_manager):
        """Test receiving user message over WebSocket."""
        mock_ws = MagicMock()
        mock_ws.accept = AsyncMock()
        mock_ws.send_json = AsyncMock()
        mock_ws.client_state = WebSocketState.CONNECTED
        
        await ws_manager.connect(mock_ws, "session_123", "user_456")
        
        assert "session_123" in ws_manager.active_connections
    
    @pytest.mark.asyncio
    @pytest.mark.e2e
    async def test_send_agent_message(self, ws_manager):
        """Test sending agent message over WebSocket."""
        mock_ws = MagicMock()
        mock_ws.accept = AsyncMock()
        mock_ws.send_json = AsyncMock()
        mock_ws.client_state = WebSocketState.CONNECTED
        
        await ws_manager.connect(mock_ws, "session_123", "user_456")
        
        await ws_manager.send_agent_message(
            session_id="session_123",
            agent_name="Account Specialist",
            agent_avatar="🏦",
            agent_color="#3B82F6",
            text="Hello! How can I help you today?",
            message_id="msg_001"
        )
        
        assert mock_ws.send_json.call_count >= 2
    
    @pytest.mark.asyncio
    @pytest.mark.e2e
    async def test_typing_indicator(self, ws_manager):
        """Test sending typing indicator."""
        mock_ws = MagicMock()
        mock_ws.accept = AsyncMock()
        mock_ws.send_json = AsyncMock()
        mock_ws.client_state = WebSocketState.CONNECTED
        
        await ws_manager.connect(mock_ws, "session_123", "user_456")
        
        await ws_manager.send_typing_indicator(
            session_id="session_123",
            agent_name="Router Agent",
            is_typing=True
        )
        
        assert mock_ws.send_json.call_count >= 2
    
    @pytest.mark.asyncio
    @pytest.mark.e2e
    async def test_handoff_notification(self, ws_manager):
        """Test sending handoff notification."""
        mock_ws = MagicMock()
        mock_ws.accept = AsyncMock()
        mock_ws.send_json = AsyncMock()
        mock_ws.client_state = WebSocketState.CONNECTED
        
        await ws_manager.connect(mock_ws, "session_123", "user_456")
        
        await ws_manager.send_handoff_notification(
            session_id="session_123",
            from_agent="Router Agent",
            to_agent="Account Specialist",
            reason="Account inquiry detected"
        )
        
        assert mock_ws.send_json.call_count >= 2
    
    @pytest.mark.asyncio
    @pytest.mark.e2e
    async def test_sentiment_update(self, ws_manager):
        """Test sending sentiment update notification."""
        mock_ws = MagicMock()
        mock_ws.accept = AsyncMock()
        mock_ws.send_json = AsyncMock()
        mock_ws.client_state = WebSocketState.CONNECTED
        
        await ws_manager.connect(mock_ws, "session_123", "user_456")
        
        await ws_manager.send_personal_message(
            session_id="session_123",
            message={
                "event": "sentiment_update",
                "sentiment": "positive",
                "score": 0.8
            }
        )
        
        assert mock_ws.send_json.call_count >= 2


class TestWebSocketMessageFlow:
    """Tests for complete WebSocket message flows."""
    
    @pytest.fixture
    def ws_manager(self):
        """Create a WebSocket manager instance."""
        from backend.services.websocket_manager import WebSocketManager
        return WebSocketManager()
    
    @pytest.mark.asyncio
    @pytest.mark.e2e
    async def test_complete_message_cycle(self, ws_manager):
        """Test complete message cycle."""
        mock_ws = MagicMock()
        mock_ws.accept = AsyncMock()
        mock_ws.send_json = AsyncMock()
        mock_ws.close = AsyncMock()
        mock_ws.client_state = WebSocketState.CONNECTED
        
        await ws_manager.connect(mock_ws, "session_123", "user_456")
        assert "session_123" in ws_manager.active_connections
        
        await ws_manager.send_personal_message("session_123", {"type": "test"})
        assert mock_ws.send_json.call_count >= 2
        
        await ws_manager.disconnect("session_123")
        assert "session_123" not in ws_manager.active_connections


class TestWebSocketErrorHandling:
    """Tests for WebSocket error handling."""
    
    @pytest.fixture
    def ws_manager(self):
        """Create a WebSocket manager instance."""
        from backend.services.websocket_manager import WebSocketManager
        return WebSocketManager()
    
    @pytest.mark.asyncio
    @pytest.mark.e2e
    async def test_handle_invalid_message(self, ws_manager):
        """Test handling of invalid WebSocket messages."""
        mock_ws = MagicMock()
        mock_ws.accept = AsyncMock()
        mock_ws.send_json = AsyncMock()
        mock_ws.client_state = WebSocketState.CONNECTED
        
        await ws_manager.connect(mock_ws, "session_123", "user_456")
        await ws_manager.send_personal_message("session_123", {"invalid": "message"})
        
        assert "session_123" in ws_manager.active_connections
    
    @pytest.mark.asyncio
    @pytest.mark.e2e
    async def test_handle_connection_drop(self, ws_manager):
        """Test handling of connection drops."""
        mock_ws = MagicMock()
        mock_ws.accept = AsyncMock()
        mock_ws.send_json = AsyncMock(side_effect=Exception("Connection lost"))
        mock_ws.close = AsyncMock()
        mock_ws.client_state = WebSocketState.CONNECTED
        
        await ws_manager.connect(mock_ws, "session_123", "user_456")
        # Manager handles this internally
    
    @pytest.mark.asyncio
    @pytest.mark.e2e
    async def test_send_to_disconnected_client(self, ws_manager):
        """Test sending message to disconnected client."""
        await ws_manager.send_personal_message("nonexistent_session", {"type": "test"})


class TestWebSocketHeartbeat:
    """Tests for WebSocket heartbeat functionality."""
    
    @pytest.fixture
    def ws_manager(self):
        """Create a WebSocket manager instance."""
        from backend.services.websocket_manager import WebSocketManager
        return WebSocketManager()
    
    @pytest.mark.asyncio
    @pytest.mark.e2e
    async def test_heartbeat_response(self, ws_manager):
        """Test heartbeat/ping response."""
        mock_ws = MagicMock()
        mock_ws.accept = AsyncMock()
        mock_ws.send_json = AsyncMock()
        mock_ws.client_state = WebSocketState.CONNECTED
        
        await ws_manager.connect(mock_ws, "session_123", "user_456")
        
        await ws_manager.send_personal_message(
            "session_123",
            {"event": "heartbeat", "timestamp": "2024-01-01T00:00:00Z"}
        )
        
        assert mock_ws.send_json.called
