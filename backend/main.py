"""
FastAPI Main Application
Multi-Specialist Customer Service System Backend
"""

import asyncio
import json
from datetime import datetime
from typing import Optional
from contextlib import asynccontextmanager

from fastapi import FastAPI, WebSocket, WebSocketDisconnect, HTTPException, Depends, Query
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse

from config import get_settings, AGENT_METADATA
from schemas import (
    SessionStartRequest, SessionStartResponse, SessionEndResponse,
    ChatHistoryResponse, UserMessageRequest, MessageResponse,
    HealthCheckResponse, ErrorResponse
)
from services import get_session_manager, get_websocket_manager, websocket_manager
from orchestrator import get_orchestrator
from db import init_db, close_db

settings = get_settings()


# =====================================================
# Application Lifespan
# =====================================================

@asynccontextmanager
async def lifespan(app: FastAPI):
    """Application startup and shutdown"""
    # Startup
    print("[STARTUP] Starting Multi-Specialist Customer Service System...")
    
    # Initialize database
    await init_db()
    print("[OK] Database initialized")
    
    # Initialize session manager
    session_manager = await get_session_manager()
    print("[OK] Session manager initialized")
    
    # Initialize orchestrator (pre-warms agents)
    orchestrator = get_orchestrator()
    print("[OK] Agent orchestrator initialized")
    
    print("[READY] System ready to serve customers!")
    
    yield
    
    # Shutdown
    print("[SHUTDOWN] Shutting down...")
    await close_db()
    print("[OK] Shutdown complete")


# =====================================================
# FastAPI Application
# =====================================================

app = FastAPI(
    title=settings.app_name,
    version=settings.app_version,
    description="Multi-Agent Customer Service System with AWS Bedrock Nova Pro",
    lifespan=lifespan
)

# CORS Middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # Allow all origins for development
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


# =====================================================
# Health Check Endpoint
# =====================================================

@app.get("/health", response_model=HealthCheckResponse, tags=["Health"])
async def health_check():
    """Check system health status"""
    return HealthCheckResponse(
        status="healthy",
        version=settings.app_version,
        timestamp=datetime.utcnow(),
        services={
            "api": "operational",
            "websocket": "operational",
            "database": "operational",
            "agents": "operational"
        }
    )


# =====================================================
# Session Endpoints
# =====================================================

@app.post(
    f"{settings.api_v1_prefix}/sessions/start",
    response_model=SessionStartResponse,
    tags=["Sessions"]
)
async def start_session(request: SessionStartRequest):
    """
    Start a new chat session.
    
    Returns session ID, JWT token, and WebSocket URL for real-time communication.
    """
    session_manager = await get_session_manager()
    
    result = await session_manager.create_session(
        user_id=request.user_id,
        user_name=request.user_name,
        channel=request.channel.value,
        metadata=request.metadata
    )
    
    return SessionStartResponse(
        session_id=result["session_id"],
        token=result["token"],
        expires_in=result["expires_in"],
        websocket_url=f"ws://localhost:8000/ws/{result['session_id']}"
    )


@app.post(
    f"{settings.api_v1_prefix}/sessions/{{session_id}}/end",
    response_model=SessionEndResponse,
    tags=["Sessions"]
)
async def end_session(session_id: str):
    """
    End a chat session and archive it.
    """
    session_manager = await get_session_manager()
    
    result = await session_manager.end_session(session_id)
    
    if "error" in result:
        raise HTTPException(status_code=404, detail=result["error"])
    
    return SessionEndResponse(
        message=result["message"],
        session_id=result["session_id"],
        duration_seconds=result["duration_seconds"],
        message_count=result["message_count"]
    )


# =====================================================
# Chat History Endpoint
# =====================================================

@app.get(
    f"{settings.api_v1_prefix}/history/{{user_id}}",
    response_model=ChatHistoryResponse,
    tags=["History"]
)
async def get_chat_history(
    user_id: str,
    limit: int = Query(default=10, ge=1, le=100)
):
    """
    Retrieve chat history for a user.
    
    Returns list of past sessions with messages.
    """
    session_manager = await get_session_manager()
    
    result = await session_manager.get_user_history(user_id, limit=limit)
    
    return ChatHistoryResponse(
        user_id=result["user_id"],
        total_sessions=result["total_sessions"],
        history=result["history"]
    )


# =====================================================
# REST Message Endpoint (Alternative to WebSocket)
# =====================================================

@app.post(
    f"{settings.api_v1_prefix}/sessions/{{session_id}}/message",
    response_model=MessageResponse,
    tags=["Messages"]
)
async def send_message(session_id: str, request: UserMessageRequest):
    """
    Send a message via REST API (alternative to WebSocket).
    
    Processes the message through the full agent workflow and returns the response.
    """
    session_manager = await get_session_manager()
    orchestrator = get_orchestrator()
    
    # Get session data
    session_data = await session_manager.get_session(session_id)
    if not session_data:
        raise HTTPException(status_code=404, detail="Session not found")
    
    # Store user message
    await session_manager.update_session_history(
        session_id=session_id,
        role="user",
        content=request.text,
        sender_name=session_data["user_name"]
    )
    
    # Process through orchestrator
    result = await orchestrator.process_message(
        session_id=session_id,
        user_id=session_data["user_id"],
        user_message=request.text,
        chat_history=session_data.get("chat_history", []),
        user_context={"user_id": session_data["user_id"]}
    )
    
    # Store agent response
    message_id = await session_manager.update_session_history(
        session_id=session_id,
        role="assistant",
        content=result["response"],
        sender_name=result["agent_name"],
        sentiment_data=result.get("sentiment"),
        agent_metadata=result.get("agent_metadata")
    )
    
    return MessageResponse(
        message_id=message_id,
        session_id=session_id,
        agent_name=result["agent_name"],
        agent_metadata=result["agent_metadata"],
        content=result["response"],
        sentiment=result.get("sentiment"),
        timestamp=datetime.utcnow()
    )


# =====================================================
# WebSocket Endpoint
# =====================================================

@app.websocket("/ws/{session_id}")
async def websocket_endpoint(
    websocket: WebSocket,
    session_id: str,
    token: Optional[str] = Query(default=None)
):
    """
    WebSocket endpoint for real-time chat.
    
    Events:
    - Client → Server: user_message, user_typing, heartbeat
    - Server → Client: agent_message, agent_typing, agent_handoff, sentiment_update, error
    """
    session_manager = await get_session_manager()
    ws_manager = get_websocket_manager()
    orchestrator = get_orchestrator()
    
    # Verify session exists
    session_data = await session_manager.get_session(session_id)
    if not session_data:
        await websocket.close(code=4004, reason="Session not found")
        return
    
    # Verify token if provided
    if token:
        payload = session_manager.verify_token(token)
        if not payload or payload.get("session_id") != session_id:
            await websocket.close(code=4001, reason="Invalid token")
            return
    
    # Connect
    user_id = session_data["user_id"]
    connected = await ws_manager.connect(websocket, session_id, user_id)
    
    if not connected:
        return
    
    try:
        while True:
            # Receive message
            data = await websocket.receive_json()
            event = data.get("event")
            
            if event == "user_message":
                # Handle user message
                user_text = data.get("text", "")
                
                if not user_text.strip():
                    await ws_manager.send_error(session_id, "EMPTY_MESSAGE", "Message cannot be empty")
                    continue
                
                # Store user message
                await session_manager.update_session_history(
                    session_id=session_id,
                    role="user",
                    content=user_text,
                    sender_name=session_data["user_name"]
                )
                
                # Send typing indicator
                await ws_manager.send_typing_indicator(session_id, "Router Agent", True)
                
                # Process through orchestrator
                result = await orchestrator.process_message(
                    session_id=session_id,
                    user_id=user_id,
                    user_message=user_text,
                    chat_history=session_data.get("chat_history", []),
                    user_context={"user_id": user_id}
                )
                
                # Send sentiment update if available
                if result.get("sentiment"):
                    sentiment = result["sentiment"]
                    await ws_manager.send_sentiment_update(
                        session_id=session_id,
                        sentiment=sentiment.get("sentiment", "neutral"),
                        score=sentiment.get("score", 0),
                        emotion=sentiment.get("emotion", "neutral"),
                        urgency=sentiment.get("urgency", "medium")
                    )
                
                # Send handoff notification if routing occurred
                if result.get("routing"):
                    routing = result["routing"]
                    primary = routing.get("primary")
                    if primary:
                        primary_meta = AGENT_METADATA.get(primary, {})
                        await ws_manager.send_handoff_notification(
                            session_id=session_id,
                            from_agent="Router Agent",
                            to_agent=primary_meta.get("name", primary),
                            reason=f"Routing with {routing.get('confidence', 0):.0%} confidence"
                        )
                
                # Stop typing indicator
                await ws_manager.send_typing_indicator(session_id, "Router Agent", False)
                
                # Send agent response
                agent_meta = result.get("agent_metadata", {})
                message_id = await session_manager.update_session_history(
                    session_id=session_id,
                    role="assistant",
                    content=result["response"],
                    sender_name=result["agent_name"],
                    sentiment_data=result.get("sentiment"),
                    agent_metadata=agent_meta
                )
                
                await ws_manager.send_agent_message(
                    session_id=session_id,
                    agent_name=result["agent_name"],
                    agent_avatar=agent_meta.get("avatar", "🤖"),
                    agent_color=agent_meta.get("color", "#666666"),
                    text=result["response"],
                    message_id=message_id
                )
                
                # Refresh session data for next iteration
                session_data = await session_manager.get_session(session_id)
            
            elif event == "user_typing":
                # Handle typing indicator (can be used for analytics)
                is_typing = data.get("is_typing", False)
                # Could broadcast to agents or log
                pass
            
            elif event == "heartbeat":
                # Handle heartbeat
                await ws_manager.heartbeat(session_id)
            
            else:
                await ws_manager.send_error(
                    session_id,
                    "UNKNOWN_EVENT",
                    f"Unknown event type: {event}"
                )
    
    except WebSocketDisconnect:
        await ws_manager.disconnect(session_id)
    except Exception as e:
        print(f"WebSocket error: {e}")
        await ws_manager.send_error(session_id, "INTERNAL_ERROR", str(e))
        await ws_manager.disconnect(session_id)


# =====================================================
# Agent Info Endpoint
# =====================================================

@app.get(f"{settings.api_v1_prefix}/agents", tags=["Agents"])
async def get_agents():
    """Get information about all available agents"""
    return {
        "agents": AGENT_METADATA,
        "total": len(AGENT_METADATA)
    }


# =====================================================
# Metrics Endpoint
# =====================================================

@app.get(f"{settings.api_v1_prefix}/metrics", tags=["Metrics"])
async def get_metrics():
    """Get system metrics"""
    ws_manager = get_websocket_manager()
    
    return {
        "active_connections": ws_manager.get_active_connections_count(),
        "timestamp": datetime.utcnow().isoformat(),
        "performance_targets": {
            "router_decision_ms": settings.router_decision_timeout_ms,
            "specialist_response_ms": settings.specialist_response_timeout_ms,
            "supervisor_review_ms": settings.supervisor_review_timeout_ms,
            "total_response_ms": settings.total_response_timeout_ms
        }
    }


# =====================================================
# Error Handlers
# =====================================================

@app.exception_handler(HTTPException)
async def http_exception_handler(request, exc):
    return JSONResponse(
        status_code=exc.status_code,
        content={
            "error": "HTTP_ERROR",
            "code": str(exc.status_code),
            "message": exc.detail
        }
    )


@app.exception_handler(Exception)
async def general_exception_handler(request, exc):
    return JSONResponse(
        status_code=500,
        content={
            "error": "INTERNAL_ERROR",
            "code": "500",
            "message": "An internal error occurred"
        }
    )


# =====================================================
# Run Application
# =====================================================

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(
        "main:app",
        host="0.0.0.0",
        port=8000,
        reload=settings.debug
    )
