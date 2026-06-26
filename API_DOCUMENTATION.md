# API Documentation: Multi-Specialist Customer Service System

**Version:** 1.0  
**Date:** 2026-01-31

---

## 1. Introduction

This document provides a complete reference for the API of the Multi-Specialist Customer Service System. The API is built using FastAPI and provides both REST endpoints for session management and WebSocket support for real-time chat.

### 1.1. Base URL

- **Production:** `https://api.yourdomain.com/v1`
- **Development:** `http://localhost:8000/api/v1`

### 1.2. Authentication

All endpoints are secured using JSON Web Tokens (JWT). A valid `Authorization` header with a Bearer token is required for all requests.

```http
Authorization: Bearer <your_jwt_token>
```

---

## 2. REST API Endpoints

### 2.1. Sessions

#### `POST /sessions/start`

Starts a new chat session and returns a session ID and a JWT for authentication.

- **Request Body:**

```json
{
  "user_id": "customer123",
  "user_name": "John Doe",
  "channel": "web"
}
```

- **Response (200 OK):**

```json
{
  "session_id": "sess_abc123",
  "token": "ey...",
  "expires_in": 3600
}
```

#### `POST /sessions/{session_id}/end`

Ends a chat session and archives the conversation.

- **Parameters:**
    - `session_id` (string, path): The ID of the session to end.

- **Response (200 OK):**

```json
{
  "message": "Session ended successfully."
}
```

### 2.2. Chat History

#### `GET /history/{user_id}`

Retrieves the chat history for a specific user.

- **Parameters:**
    - `user_id` (string, path): The ID of the user.

- **Response (200 OK):**

```json
{
  "history": [
    {
      "session_id": "sess_abc123",
      "started_at": "2026-01-31T10:00:00Z",
      "messages": [...]
    }
  ]
}
```

---

## 3. WebSocket API

The WebSocket API is the primary method for real-time communication between the client and the agentic system.

### 3.1. Connection URL

```
wss://api.yourdomain.com/ws/{session_id}?token=<your_jwt_token>
```

- **Parameters:**
    - `session_id` (string, path): The ID of the chat session.
    - `token` (string, query): The JWT obtained from the `/sessions/start` endpoint.

### 3.2. Message Format

All messages sent over the WebSocket are in JSON format and follow a standardized structure.

```json
{
  "event": "event_name",
  "payload": {
    ...
  }
}
```

### 3.3. Client-to-Server Events

#### `user_message`

Sent when the user sends a new message.

- **Payload:**

```json
{
  "text": "I need to check my account balance."
}
```

#### `user_typing`

Sent when the user starts or stops typing.

- **Payload:**

```json
{
  "is_typing": true
}
```

### 3.4. Server-to-Client Events

#### `agent_message`

Sent when an agent sends a message to the user.

- **Payload:**

```json
{
  "agent_name": "Transaction Specialist",
  "agent_avatar": "transaction",
  "text": "I can help with that. Please allow me a moment to retrieve your balance."
}
```

#### `agent_typing`

Sent when an agent starts or stops processing a response.

- **Payload:**

```json
{
  "agent_name": "Transaction Specialist",
  "is_typing": true
}
```

#### `agent_handoff`

Sent when the conversation is routed from one agent to another.

- **Payload:**

```json
{
  "from_agent": "Router Agent",
  "to_agent": "Fraud Prevention Specialist",
  "reason": "User is reporting suspicious activity."
}
```

#### `sentiment_update`

Sent after each user message to provide real-time sentiment analysis.

- **Payload:**

```json
{
  "sentiment": "negative",
  "score": -0.75,
  "emotion": "frustrated"
}
```

#### `error`

Sent when an error occurs.

- **Payload:**

```json
{
  "code": 500,
  "message": "An internal error occurred."
}
```

---

## 4. API Usage Example

1.  **Client:** `POST /sessions/start` to get a session ID and token.
2.  **Client:** Connect to `wss://api.yourdomain.com/ws/{session_id}?token={token}`.
3.  **Client:** Sends a `user_message` event.
4.  **Server:** Responds with an `agent_typing` event (is_typing: true).
5.  **Server:** Responds with a `sentiment_update` event.
6.  **Server:** May send an `agent_handoff` event if routing occurs.
7.  **Server:** Responds with an `agent_message` event containing the final response.
8.  **Server:** Responds with an `agent_typing` event (is_typing: false).
9.  **Client:** When the conversation is over, call `POST /sessions/{session_id}/end`.
