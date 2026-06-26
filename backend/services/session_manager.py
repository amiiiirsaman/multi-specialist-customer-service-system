"""
Session Management Service
Handles session creation, storage, and Redis caching.
"""

import json
import re
import uuid
from datetime import datetime, timedelta
from typing import Optional, Dict, Any, List

import redis.asyncio as redis
from jose import jwt, JWTError

from config import get_settings
from db import Session, Message, get_db_session
from sqlalchemy import select, update
from sqlalchemy.ext.asyncio import AsyncSession

settings = get_settings()


class SessionManager:
    """Manages chat sessions with Redis caching and PostgreSQL persistence"""
    
    def __init__(self):
        self.redis_client: Optional[redis.Redis] = None
        self.session_prefix = "session:"
        self.user_sessions_prefix = "user_sessions:"
    
    async def connect(self):
        """Initialize Redis connection (optional - graceful fallback if unavailable)"""
        try:
            self.redis_client = redis.from_url(
                settings.get_redis_url,
                encoding="utf-8",
                decode_responses=True
            )
            # Test connection
            await self.redis_client.ping()
            print("[OK] Redis connected")
        except Exception as e:
            print(f"[WARN] Redis not available, using database only: {e}")
            self.redis_client = None
    
    async def disconnect(self):
        """Close Redis connection"""
        if self.redis_client:
            await self.redis_client.close()
    
    def _create_token(self, session_id: str, user_id: str) -> str:
        """Create JWT token for session authentication"""
        expire = datetime.utcnow() + timedelta(minutes=settings.jwt_access_token_expire_minutes)
        payload = {
            "session_id": session_id,
            "user_id": user_id,
            "exp": expire,
            "type": "session"
        }
        return jwt.encode(payload, settings.jwt_secret_key, algorithm=settings.jwt_algorithm)
    
    def verify_token(self, token: str) -> Optional[Dict[str, Any]]:
        """Verify JWT token and return payload"""
        try:
            payload = jwt.decode(token, settings.jwt_secret_key, algorithms=[settings.jwt_algorithm])
            return payload
        except JWTError:
            return None
    
    async def create_session(
        self,
        user_id: str,
        user_name: str,
        channel: str = "web",
        metadata: Optional[Dict[str, Any]] = None
    ) -> Dict[str, Any]:
        """
        Create a new chat session.
        
        Args:
            user_id: User identifier
            user_name: Display name
            channel: Channel type (web, mobile, api)
            metadata: Additional session metadata
            
        Returns:
            Dict with session_id, token, and connection info
        """
        session_id = str(uuid.uuid4())
        token = self._create_token(session_id, user_id)
        
        # Create session in database
        async with get_db_session() as db:
            db_session = Session(
                id=uuid.UUID(session_id),
                user_id=user_id,
                user_name=user_name,
                channel=channel,
                token=token,
                status="active",
                session_metadata=metadata or {}
            )
            db.add(db_session)
            await db.commit()
        
        # Cache session in Redis
        session_data = {
            "session_id": session_id,
            "user_id": user_id,
            "user_name": user_name,
            "channel": channel,
            "status": "active",
            "created_at": datetime.utcnow().isoformat(),
            "metadata": metadata or {},
            "chat_history": []
        }
        
        if self.redis_client:
            await self.redis_client.setex(
                f"{self.session_prefix}{session_id}",
                settings.jwt_access_token_expire_minutes * 60,
                json.dumps(session_data)
            )
            
            # Track user's active sessions
            await self.redis_client.sadd(f"{self.user_sessions_prefix}{user_id}", session_id)
        
        return {
            "session_id": session_id,
            "token": token,
            "expires_in": settings.jwt_access_token_expire_minutes * 60,
            "websocket_url": f"/ws/{session_id}"
        }
    
    async def get_session(self, session_id: str) -> Optional[Dict[str, Any]]:
        """
        Get session data from cache or database.
        
        Args:
            session_id: Session identifier
            
        Returns:
            Session data dict or None
        """
        # Try cache first
        if self.redis_client:
            cached = await self.redis_client.get(f"{self.session_prefix}{session_id}")
            if cached:
                return json.loads(cached)
        
        # Fallback to database
        async with get_db_session() as db:
            result = await db.execute(
                select(Session).where(Session.id == uuid.UUID(session_id))
            )
            db_session = result.scalar_one_or_none()
            
            if db_session:
                session_data = {
                    "session_id": str(db_session.id),
                    "user_id": db_session.user_id,
                    "user_name": db_session.user_name,
                    "channel": db_session.channel,
                    "status": db_session.status,
                    "created_at": db_session.created_at.isoformat() if db_session.created_at else None,
                    "metadata": db_session.metadata or {},
                    "chat_history": []
                }
                
                # Re-cache
                if self.redis_client and db_session.status == "active":
                    await self.redis_client.setex(
                        f"{self.session_prefix}{session_id}",
                        3600,  # 1 hour
                        json.dumps(session_data)
                    )
                
                return session_data
        
        return None
    
    async def update_session_history(
        self,
        session_id: str,
        role: str,
        content: str,
        sender_name: str,
        sentiment_data: Optional[Dict[str, Any]] = None,
        agent_metadata: Optional[Dict[str, Any]] = None
    ) -> str:
        """
        Add a message to session history.
        
        Args:
            session_id: Session identifier
            role: Message role (user, assistant)
            content: Message content
            sender_name: Name of sender
            sentiment_data: Optional sentiment analysis
            agent_metadata: Optional agent info
            
        Returns:
            Message ID
        """
        message_id = str(uuid.uuid4())
        
        # Ensure content is a string (handle AWS Bedrock list format)
        if isinstance(content, list):
            text_parts = []
            for block in content:
                if isinstance(block, dict) and block.get('type') == 'text':
                    text_parts.append(block.get('text', ''))
                elif isinstance(block, dict) and 'text' in block:
                    text_parts.append(block['text'])
                elif isinstance(block, str):
                    text_parts.append(block)
            content = '\n'.join(text_parts).strip()
        elif not isinstance(content, str):
            content = str(content)
        
        # Strip <thinking>...</thinking> tags from content
        content = re.sub(r'<thinking>.*?</thinking>\s*', '', content, flags=re.DOTALL).strip()
        
        # Ensure sentiment_data is JSON serializable
        if sentiment_data and not isinstance(sentiment_data, (str, dict)):
            sentiment_data = str(sentiment_data)
        
        # Ensure agent_metadata is JSON serializable  
        if agent_metadata and not isinstance(agent_metadata, (str, dict)):
            agent_metadata = str(agent_metadata)
        
        # Store in database
        async with get_db_session() as db:
            db_message = Message(
                id=uuid.UUID(message_id),
                session_id=uuid.UUID(session_id),
                sender_type="user" if role == "user" else "agent",
                sender_name=sender_name,
                content=content,
                sentiment_data=sentiment_data,
                agent_metadata=agent_metadata
            )
            db.add(db_message)
            await db.commit()
        
        # Update cache
        if self.redis_client:
            session_data = await self.get_session(session_id)
            if session_data:
                message = {
                    "role": "user" if role == "user" else "assistant",
                    "content": content,
                    "sender_name": sender_name,
                    "timestamp": datetime.utcnow().isoformat()
                }
                session_data["chat_history"].append(message)
                
                # Keep only last 50 messages in cache
                if len(session_data["chat_history"]) > 50:
                    session_data["chat_history"] = session_data["chat_history"][-50:]
                
                await self.redis_client.setex(
                    f"{self.session_prefix}{session_id}",
                    3600,
                    json.dumps(session_data)
                )
        
        return message_id
    
    async def end_session(self, session_id: str) -> Dict[str, Any]:
        """
        End a chat session.
        
        Args:
            session_id: Session identifier
            
        Returns:
            Session summary
        """
        session_data = await self.get_session(session_id)
        
        if not session_data:
            return {"error": "Session not found"}
        
        # Update database
        async with get_db_session() as db:
            await db.execute(
                update(Session)
                .where(Session.id == uuid.UUID(session_id))
                .values(status="ended", ended_at=datetime.utcnow())
            )
            await db.commit()
            
            # Get message count
            result = await db.execute(
                select(Message).where(Message.session_id == uuid.UUID(session_id))
            )
            messages = result.scalars().all()
            message_count = len(messages)
        
        # Calculate duration
        created_at = datetime.fromisoformat(session_data["created_at"])
        duration_seconds = int((datetime.utcnow() - created_at).total_seconds())
        
        # Remove from cache
        if self.redis_client:
            await self.redis_client.delete(f"{self.session_prefix}{session_id}")
            await self.redis_client.srem(
                f"{self.user_sessions_prefix}{session_data['user_id']}", 
                session_id
            )
        
        return {
            "message": "Session ended successfully.",
            "session_id": session_id,
            "duration_seconds": duration_seconds,
            "message_count": message_count
        }
    
    async def get_user_history(self, user_id: str, limit: int = 10) -> Dict[str, Any]:
        """
        Get chat history for a user.
        
        Args:
            user_id: User identifier
            limit: Maximum number of sessions to return
            
        Returns:
            Dict with user's chat history
        """
        async with get_db_session() as db:
            # Get user's sessions
            result = await db.execute(
                select(Session)
                .where(Session.user_id == user_id)
                .order_by(Session.created_at.desc())
                .limit(limit)
            )
            sessions = result.scalars().all()
            
            history = []
            for session in sessions:
                # Get messages for each session
                msg_result = await db.execute(
                    select(Message)
                    .where(Message.session_id == session.id)
                    .order_by(Message.created_at)
                )
                messages = msg_result.scalars().all()
                
                history.append({
                    "session_id": str(session.id),
                    "started_at": session.created_at.isoformat() if session.created_at else None,
                    "ended_at": session.ended_at.isoformat() if session.ended_at else None,
                    "status": session.status,
                    "message_count": len(messages),
                    "messages": [msg.to_dict() for msg in messages]
                })
            
            return {
                "user_id": user_id,
                "total_sessions": len(history),
                "history": history
            }


# Singleton instance
_session_manager: Optional[SessionManager] = None


async def get_session_manager() -> SessionManager:
    """Get or create session manager singleton"""
    global _session_manager
    if _session_manager is None:
        _session_manager = SessionManager()
        await _session_manager.connect()
    return _session_manager
