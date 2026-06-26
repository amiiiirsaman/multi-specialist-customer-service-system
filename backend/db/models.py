"""
Database Models for Multi-Specialist Customer Service System
SQLAlchemy ORM Models
"""

from datetime import datetime
from typing import Optional, Dict, Any
import os
import uuid
from sqlalchemy import (
    Column, String, Text, DateTime, Integer, ForeignKey, 
    Numeric, Enum as SQLEnum, Index, JSON
)
from sqlalchemy.dialects.postgresql import UUID as PostgresUUID, JSONB
from sqlalchemy.orm import relationship, declarative_base
from sqlalchemy.sql import func
from sqlalchemy import TypeDecorator
from sqlalchemy.types import CHAR, TypeEngine

Base = declarative_base()

# Check if using SQLite for development
USE_SQLITE = os.environ.get("USE_SQLITE", "true").lower() == "true"


class GUID(TypeDecorator):
    """Platform-independent GUID type.
    Uses PostgreSQL UUID when available, otherwise stores as String(36).
    """
    impl = CHAR
    cache_ok = True

    def load_dialect_impl(self, dialect) -> TypeEngine:
        if dialect.name == 'postgresql':
            return dialect.type_descriptor(PostgresUUID(as_uuid=True))
        else:
            return dialect.type_descriptor(CHAR(36))

    def process_bind_param(self, value, dialect):
        if value is None:
            return value
        elif dialect.name == 'postgresql':
            return value
        else:
            return str(value)

    def process_result_value(self, value, dialect):
        if value is None:
            return value
        if isinstance(value, uuid.UUID):
            return value
        return uuid.UUID(value)


class JSONType(TypeDecorator):
    """Platform-independent JSON type.
    Uses JSONB on PostgreSQL for better performance, JSON otherwise.
    """
    impl = JSON
    cache_ok = True

    def load_dialect_impl(self, dialect) -> TypeEngine:
        if dialect.name == 'postgresql':
            return dialect.type_descriptor(JSONB())
        else:
            return dialect.type_descriptor(JSON())


class Session(Base):
    """Chat session model"""
    __tablename__ = "sessions"
    
    id = Column(GUID(), primary_key=True, default=uuid.uuid4)
    user_id = Column(String(255), nullable=False, index=True)
    user_name = Column(String(255), nullable=False)
    channel = Column(String(50), nullable=False, default="web")
    token = Column(Text, nullable=False)
    status = Column(String(20), nullable=False, default="active")
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    ended_at = Column(DateTime(timezone=True), nullable=True)
    session_metadata = Column(JSONType(), default={})
    
    # Relationships
    messages = relationship("Message", back_populates="session", cascade="all, delete-orphan")
    handoffs = relationship("AgentHandoff", back_populates="session", cascade="all, delete-orphan")
    reviews = relationship("SupervisorReview", back_populates="session", cascade="all, delete-orphan")
    metrics = relationship("PerformanceMetric", back_populates="session", cascade="all, delete-orphan")
    
    __table_args__ = (
        Index("idx_sessions_status", "status"),
        Index("idx_sessions_created_at", "created_at"),
    )
    
    def to_dict(self) -> Dict[str, Any]:
        return {
            "session_id": str(self.id),
            "user_id": self.user_id,
            "user_name": self.user_name,
            "channel": self.channel,
            "status": self.status,
            "created_at": self.created_at.isoformat() if self.created_at else None,
            "ended_at": self.ended_at.isoformat() if self.ended_at else None,
        }


class Message(Base):
    """Chat message model"""
    __tablename__ = "messages"
    
    id = Column(GUID(), primary_key=True, default=uuid.uuid4)
    session_id = Column(GUID(), ForeignKey("sessions.id", ondelete="CASCADE"), nullable=False)
    sender_type = Column(String(20), nullable=False)  # 'user', 'agent', 'system'
    sender_name = Column(String(100), nullable=False)
    content = Column(Text, nullable=False)
    sentiment_data = Column(JSONType(), nullable=True)
    agent_metadata = Column(JSONType(), nullable=True)  # color, avatar, etc.
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    
    # Relationships
    session = relationship("Session", back_populates="messages")
    reviews = relationship("SupervisorReview", back_populates="message", cascade="all, delete-orphan")
    
    __table_args__ = (
        Index("idx_messages_session_id", "session_id"),
        Index("idx_messages_created_at", "created_at"),
        Index("idx_messages_sender_type", "sender_type"),
    )
    
    def to_dict(self) -> Dict[str, Any]:
        return {
            "id": str(self.id),
            "session_id": str(self.session_id),
            "sender_type": self.sender_type,
            "sender_name": self.sender_name,
            "content": self.content,
            "sentiment_data": self.sentiment_data,
            "agent_metadata": self.agent_metadata,
            "timestamp": self.created_at.isoformat() if self.created_at else None,
        }


class AgentHandoff(Base):
    """Agent handoff tracking model"""
    __tablename__ = "agent_handoffs"
    
    id = Column(GUID(), primary_key=True, default=uuid.uuid4)
    session_id = Column(GUID(), ForeignKey("sessions.id", ondelete="CASCADE"), nullable=False)
    from_agent = Column(String(100), nullable=False)
    to_agent = Column(String(100), nullable=False)
    reason = Column(Text, nullable=True)
    confidence = Column(Numeric(3, 2), nullable=True)
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    
    # Relationships
    session = relationship("Session", back_populates="handoffs")
    
    __table_args__ = (
        Index("idx_handoffs_session_id", "session_id"),
    )
    
    def to_dict(self) -> Dict[str, Any]:
        return {
            "id": str(self.id),
            "session_id": str(self.session_id),
            "from_agent": self.from_agent,
            "to_agent": self.to_agent,
            "reason": self.reason,
            "confidence": float(self.confidence) if self.confidence else None,
            "timestamp": self.created_at.isoformat() if self.created_at else None,
        }


class SupervisorReview(Base):
    """Supervisor review tracking model"""
    __tablename__ = "supervisor_reviews"
    
    id = Column(GUID(), primary_key=True, default=uuid.uuid4)
    session_id = Column(GUID(), ForeignKey("sessions.id", ondelete="CASCADE"), nullable=False)
    message_id = Column(GUID(), ForeignKey("messages.id", ondelete="CASCADE"), nullable=False)
    specialist_agent = Column(String(100), nullable=False)
    original_response = Column(Text, nullable=False)
    final_response = Column(Text, nullable=False)
    status = Column(String(20), nullable=False)  # 'approved', 'rejected', 'modified'
    feedback = Column(Text, nullable=True)
    reviewed_at = Column(DateTime(timezone=True), server_default=func.now())
    
    # Relationships
    session = relationship("Session", back_populates="reviews")
    message = relationship("Message", back_populates="reviews")
    
    __table_args__ = (
        Index("idx_reviews_session_id", "session_id"),
        Index("idx_reviews_status", "status"),
    )
    
    def to_dict(self) -> Dict[str, Any]:
        return {
            "id": str(self.id),
            "session_id": str(self.session_id),
            "message_id": str(self.message_id),
            "specialist_agent": self.specialist_agent,
            "original_response": self.original_response,
            "final_response": self.final_response,
            "status": self.status,
            "feedback": self.feedback,
            "reviewed_at": self.reviewed_at.isoformat() if self.reviewed_at else None,
        }


class PerformanceMetric(Base):
    """Performance metrics for calibration"""
    __tablename__ = "performance_metrics"
    
    id = Column(GUID(), primary_key=True, default=uuid.uuid4)
    session_id = Column(GUID(), ForeignKey("sessions.id", ondelete="CASCADE"), nullable=False)
    message_id = Column(GUID(), ForeignKey("messages.id", ondelete="CASCADE"), nullable=True)
    metric_type = Column(String(50), nullable=False)  # 'router_decision', 'specialist_response', etc.
    duration_ms = Column(Integer, nullable=False)
    agent_name = Column(String(100), nullable=True)
    metric_metadata = Column(JSONType(), default={})
    recorded_at = Column(DateTime(timezone=True), server_default=func.now())
    
    # Relationships
    session = relationship("Session", back_populates="metrics")
    
    __table_args__ = (
        Index("idx_metrics_session_id", "session_id"),
        Index("idx_metrics_type", "metric_type"),
        Index("idx_metrics_recorded_at", "recorded_at"),
    )
    
    def to_dict(self) -> Dict[str, Any]:
        return {
            "id": str(self.id),
            "session_id": str(self.session_id),
            "message_id": str(self.message_id) if self.message_id else None,
            "metric_type": self.metric_type,
            "duration_ms": self.duration_ms,
            "agent_name": self.agent_name,
            "metric_metadata": self.metric_metadata,
            "recorded_at": self.recorded_at.isoformat() if self.recorded_at else None,
        }


class KnowledgeDocument(Base):
    """Knowledge base document tracking"""
    __tablename__ = "knowledge_documents"
    
    id = Column(GUID(), primary_key=True, default=uuid.uuid4)
    title = Column(String(500), nullable=False)
    content = Column(Text, nullable=False)
    category = Column(String(100), nullable=False, index=True)
    qdrant_point_id = Column(String(255), nullable=True)
    embedding_model = Column(String(100), default="amazon.titan-embed-text-v1")
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), server_default=func.now(), onupdate=func.now())
    
    def to_dict(self) -> Dict[str, Any]:
        return {
            "id": str(self.id),
            "title": self.title,
            "content": self.content,
            "category": self.category,
            "qdrant_point_id": self.qdrant_point_id,
            "embedding_model": self.embedding_model,
            "created_at": self.created_at.isoformat() if self.created_at else None,
            "updated_at": self.updated_at.isoformat() if self.updated_at else None,
        }
