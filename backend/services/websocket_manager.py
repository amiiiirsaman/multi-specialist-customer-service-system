"""
WebSocket Connection Manager
Handles WebSocket connections and real-time messaging.
"""

import json
import asyncio
from typing import Dict, Set, Optional, Any
from datetime import datetime
from dataclasses import dataclass, field

from fastapi import WebSocket, WebSocketDisconnect
from starlette.websockets import WebSocketState

from config import get_settings

settings = get_settings()


@dataclass
class ConnectionInfo:
    """Information about a WebSocket connection"""
    websocket: WebSocket
    session_id: str
    user_id: str
    connected_at: datetime = field(default_factory=datetime.utcnow)
    last_activity: datetime = field(default_factory=datetime.utcnow)


class WebSocketManager:
    """Manages WebSocket connections for real-time chat"""
    
    def __init__(self):
        # session_id -> ConnectionInfo
        self.active_connections: Dict[str, ConnectionInfo] = {}
        # user_id -> Set[session_id]
        self.user_sessions: Dict[str, Set[str]] = {}
        # Lock for thread-safe operations
        self._lock = asyncio.Lock()
    
    async def connect(self, websocket: WebSocket, session_id: str, user_id: str) -> bool:
        """
        Accept and register a new WebSocket connection.
        
        Args:
            websocket: The WebSocket connection
            session_id: Session identifier
            user_id: User identifier
            
        Returns:
            True if connection successful
        """
        try:
            await websocket.accept()
            
            async with self._lock:
                # Store connection info
                self.active_connections[session_id] = ConnectionInfo(
                    websocket=websocket,
                    session_id=session_id,
                    user_id=user_id
                )
                
                # Track user's sessions
                if user_id not in self.user_sessions:
                    self.user_sessions[user_id] = set()
                self.user_sessions[user_id].add(session_id)
            
            # Send connection confirmation
            await self.send_personal_message(session_id, {
                "event": "connected",
                "session_id": session_id,
                "timestamp": datetime.utcnow().isoformat()
            })
            
            return True
            
        except Exception as e:
            print(f"WebSocket connection error: {e}")
            return False
    
    async def disconnect(self, session_id: str):
        """
        Remove a WebSocket connection.
        
        Args:
            session_id: Session identifier
        """
        async with self._lock:
            if session_id in self.active_connections:
                conn_info = self.active_connections[session_id]
                
                # Remove from user's sessions
                if conn_info.user_id in self.user_sessions:
                    self.user_sessions[conn_info.user_id].discard(session_id)
                    if not self.user_sessions[conn_info.user_id]:
                        del self.user_sessions[conn_info.user_id]
                
                # Close websocket if still open
                try:
                    if conn_info.websocket.client_state == WebSocketState.CONNECTED:
                        await conn_info.websocket.close()
                except Exception:
                    pass
                
                # Remove connection
                del self.active_connections[session_id]
    
    async def send_personal_message(self, session_id: str, message: Dict[str, Any]):
        """
        Send a message to a specific session.
        
        Args:
            session_id: Target session
            message: Message data to send
        """
        if session_id in self.active_connections:
            conn_info = self.active_connections[session_id]
            try:
                if conn_info.websocket.client_state == WebSocketState.CONNECTED:
                    await conn_info.websocket.send_json(message)
                    conn_info.last_activity = datetime.utcnow()
            except Exception as e:
                print(f"Error sending message to {session_id}: {e}")
                await self.disconnect(session_id)
    
    async def send_agent_message(
        self,
        session_id: str,
        agent_name: str,
        agent_avatar: str,
        agent_color: str,
        text: str,
        message_id: str
    ):
        """
        Send an agent message to a session.
        
        Args:
            session_id: Target session
            agent_name: Name of the responding agent
            agent_avatar: Agent avatar emoji/icon
            agent_color: Agent color hex code
            text: Message content
            message_id: Unique message identifier
        """
        await self.send_personal_message(session_id, {
            "event": "agent_message",
            "agent_name": agent_name,
            "agent_avatar": agent_avatar,
            "agent_color": agent_color,
            "text": text,
            "message_id": message_id,
            "timestamp": datetime.utcnow().isoformat()
        })
    
    async def send_typing_indicator(
        self,
        session_id: str,
        agent_name: str,
        is_typing: bool
    ):
        """
        Send typing indicator for an agent.
        
        Args:
            session_id: Target session
            agent_name: Name of the typing agent
            is_typing: Whether agent is typing
        """
        await self.send_personal_message(session_id, {
            "event": "agent_typing",
            "agent_name": agent_name,
            "is_typing": is_typing,
            "timestamp": datetime.utcnow().isoformat()
        })
    
    async def send_handoff_notification(
        self,
        session_id: str,
        from_agent: str,
        to_agent: str,
        reason: str
    ):
        """
        Notify about agent handoff.
        
        Args:
            session_id: Target session
            from_agent: Previous agent
            to_agent: New agent
            reason: Reason for handoff
        """
        await self.send_personal_message(session_id, {
            "event": "agent_handoff",
            "from_agent": from_agent,
            "to_agent": to_agent,
            "reason": reason,
            "timestamp": datetime.utcnow().isoformat()
        })
    
    async def send_sentiment_update(
        self,
        session_id: str,
        sentiment: str,
        score: float,
        emotion: str,
        urgency: str
    ):
        """
        Send sentiment analysis update.
        
        Args:
            session_id: Target session
            sentiment: Overall sentiment
            score: Sentiment score
            emotion: Detected emotion
            urgency: Urgency level
        """
        await self.send_personal_message(session_id, {
            "event": "sentiment_update",
            "sentiment": sentiment,
            "score": score,
            "emotion": emotion,
            "urgency": urgency,
            "timestamp": datetime.utcnow().isoformat()
        })
    
    async def send_error(self, session_id: str, code: str, message: str):
        """
        Send error message to session.
        
        Args:
            session_id: Target session
            code: Error code
            message: Error message
        """
        await self.send_personal_message(session_id, {
            "event": "error",
            "code": code,
            "message": message,
            "timestamp": datetime.utcnow().isoformat()
        })
    
    async def broadcast_to_user(self, user_id: str, message: Dict[str, Any]):
        """
        Broadcast message to all sessions of a user.
        
        Args:
            user_id: Target user
            message: Message data
        """
        if user_id in self.user_sessions:
            for session_id in self.user_sessions[user_id]:
                await self.send_personal_message(session_id, message)
    
    def get_active_connections_count(self) -> int:
        """Get number of active connections"""
        return len(self.active_connections)
    
    def is_connected(self, session_id: str) -> bool:
        """Check if a session is connected"""
        return session_id in self.active_connections
    
    async def heartbeat(self, session_id: str):
        """
        Handle heartbeat from client.
        
        Args:
            session_id: Session identifier
        """
        if session_id in self.active_connections:
            self.active_connections[session_id].last_activity = datetime.utcnow()
            await self.send_personal_message(session_id, {
                "event": "heartbeat_ack",
                "timestamp": datetime.utcnow().isoformat()
            })


# Singleton instance
websocket_manager = WebSocketManager()


def get_websocket_manager() -> WebSocketManager:
    """Get the WebSocket manager singleton"""
    return websocket_manager
