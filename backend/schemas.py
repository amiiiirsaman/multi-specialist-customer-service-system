"""
Pydantic Models for API Request/Response Schemas
"""

from datetime import datetime
from typing import Optional, List, Dict, Any
from pydantic import BaseModel, Field
from enum import Enum


# =====================================================
# Enums
# =====================================================

class ChannelType(str, Enum):
    WEB = "web"
    MOBILE = "mobile"
    API = "api"


class SenderType(str, Enum):
    USER = "user"
    AGENT = "agent"
    SYSTEM = "system"


class SessionStatus(str, Enum):
    ACTIVE = "active"
    ENDED = "ended"
    EXPIRED = "expired"


# =====================================================
# Session Schemas
# =====================================================

class SessionStartRequest(BaseModel):
    """Request to start a new chat session"""
    user_id: str = Field(..., description="Unique user identifier")
    user_name: str = Field(..., description="Display name for the user")
    channel: ChannelType = Field(default=ChannelType.WEB, description="Channel type")
    metadata: Optional[Dict[str, Any]] = Field(default=None, description="Additional metadata")


class SessionStartResponse(BaseModel):
    """Response after starting a new session"""
    session_id: str = Field(..., description="Unique session identifier")
    token: str = Field(..., description="JWT token for WebSocket authentication")
    expires_in: int = Field(..., description="Token expiration time in seconds")
    websocket_url: str = Field(..., description="WebSocket connection URL")


class SessionEndResponse(BaseModel):
    """Response after ending a session"""
    message: str = Field(default="Session ended successfully.")
    session_id: str
    duration_seconds: int
    message_count: int


# =====================================================
# Message Schemas
# =====================================================

class UserMessageRequest(BaseModel):
    """User message sent via REST API (alternative to WebSocket)"""
    text: str = Field(..., description="Message content", max_length=4000)
    metadata: Optional[Dict[str, Any]] = Field(default=None)


class AgentMetadata(BaseModel):
    """Agent metadata included in responses"""
    type: str
    name: str
    role: str
    color: str
    avatar: str


class SentimentData(BaseModel):
    """Sentiment analysis data"""
    sentiment: str
    score: float
    emotion: str
    urgency: str
    tone_indicators: Optional[List[str]] = None
    recommended_approach: Optional[str] = None


class MessageResponse(BaseModel):
    """Response containing agent message"""
    message_id: str
    session_id: str
    agent_name: str
    agent_metadata: AgentMetadata
    content: str
    sentiment: Optional[SentimentData] = None
    timestamp: datetime


# =====================================================
# Chat History Schemas
# =====================================================

class HistoryMessage(BaseModel):
    """Single message in chat history"""
    id: str
    sender_type: SenderType
    sender_name: str
    content: str
    sentiment: Optional[SentimentData] = None
    timestamp: datetime


class SessionHistory(BaseModel):
    """Chat history for a single session"""
    session_id: str
    started_at: datetime
    ended_at: Optional[datetime] = None
    status: SessionStatus
    message_count: int
    messages: List[HistoryMessage]


class ChatHistoryResponse(BaseModel):
    """Response for chat history endpoint"""
    user_id: str
    total_sessions: int
    history: List[SessionHistory]


# =====================================================
# WebSocket Event Schemas
# =====================================================

class WSUserMessage(BaseModel):
    """WebSocket event: User sends a message"""
    event: str = "user_message"
    text: str


class WSUserTyping(BaseModel):
    """WebSocket event: User typing indicator"""
    event: str = "user_typing"
    is_typing: bool


class WSAgentMessage(BaseModel):
    """WebSocket event: Agent sends a message"""
    event: str = "agent_message"
    agent_name: str
    agent_avatar: str
    agent_color: str
    text: str
    message_id: str


class WSAgentTyping(BaseModel):
    """WebSocket event: Agent typing indicator"""
    event: str = "agent_typing"
    agent_name: str
    is_typing: bool


class WSAgentHandoff(BaseModel):
    """WebSocket event: Agent handoff notification"""
    event: str = "agent_handoff"
    from_agent: str
    to_agent: str
    reason: str


class WSSentimentUpdate(BaseModel):
    """WebSocket event: Sentiment analysis update"""
    event: str = "sentiment_update"
    sentiment: str
    score: float
    emotion: str
    urgency: str


class WSError(BaseModel):
    """WebSocket event: Error notification"""
    event: str = "error"
    code: str
    message: str


# =====================================================
# Performance & Health Schemas
# =====================================================

class PerformanceMetrics(BaseModel):
    """Performance metrics for a request"""
    routing_ms: Optional[int] = None
    specialist_ms: Optional[int] = None
    supervisor_ms: Optional[int] = None
    total_ms: int


class HealthCheckResponse(BaseModel):
    """Health check response"""
    status: str = "healthy"
    version: str
    timestamp: datetime
    services: Dict[str, str]


# =====================================================
# Error Schemas
# =====================================================

class ErrorResponse(BaseModel):
    """Standard error response"""
    error: str
    code: str
    message: str
    details: Optional[Dict[str, Any]] = None
