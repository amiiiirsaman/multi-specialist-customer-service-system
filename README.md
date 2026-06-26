# Multi-Specialist Customer Service System

An AI-driven customer service platform with intelligent routing, real-time sentiment analysis, and a multi-agent workflow for handling support conversations across specialized domains.

## Overview

The system pairs a React frontend with a FastAPI backend and a LangGraph-based orchestration layer. Incoming requests are analyzed in parallel by a router and sentiment agent, routed to the right specialist, and then reviewed by a supervisor agent before a final response is returned.

## Architecture

```text
React + TypeScript frontend
    -> WebSocket / REST
FastAPI backend
    -> session management, auth, API endpoints
LangGraph orchestrator
    -> router + sentiment analysis
    -> specialist agent selection
    -> supervisor review
Infrastructure services
    -> PostgreSQL, Redis, Qdrant
Model layer
    -> AWS Bedrock Nova Pro
```

## Agent Workflow

The platform uses 12 total agents:

- Router Agent for intent detection and specialist assignment
- Sentiment Analysis Agent for urgency and emotion classification
- 9 specialist agents covering account, transaction, fraud, investment, loan, insurance, technical support, billing, and compliance
- Supervisor Agent for final quality review

## Tech Stack

- Frontend: React 18, TypeScript, Vite, Redux Toolkit, React Query, Tailwind CSS, Framer Motion, Playwright, Vitest
- Backend: Python 3.11, FastAPI, Uvicorn, LangChain, LangGraph, SQLAlchemy, Redis, Qdrant, WebSockets
- Cloud and AI: AWS Bedrock, PostgreSQL, Redis, Qdrant

## Repository Layout

```text
backend/
    agents/           agent implementations
    db/               database models and schema
    services/         session, websocket, and knowledge base services
    main.py           FastAPI application entrypoint
    orchestrator.py   agent orchestration flow
    Dockerfile        backend container image
frontend/
    src/              app, pages, components, store, and services
    Dockerfile        frontend container image
tests/
    unit/             backend unit tests
    e2e/              integration and websocket tests
docker-compose.yml  local multi-service environment
.env.example        environment template
```

## Requirements

- Python 3.11 or newer
- Node.js 18 or newer
- Docker and Docker Compose
- AWS credentials with Bedrock access for the full AI workflow

## Configuration

Copy [.env.example](.env.example) to `.env` and fill in the required values.

Key settings include:

- AWS access keys and region
- `BEDROCK_MODEL_ID=amazon.nova-pro-v1:0`
- PostgreSQL connection details
- Redis connection details
- Qdrant host and port
- JWT secret and token expiry settings

## Run with Docker

```bash
docker-compose up --build
```

Services exposed by the compose file:

- Frontend: http://localhost:3000
- Backend API: http://localhost:8000
- API docs: http://localhost:8000/docs
- Health check: http://localhost:8000/health

## Run Locally

### Backend

```bash
cd backend
python -m venv venv
venv\Scripts\activate
pip install -r requirements.txt
uvicorn main:app --reload
```

### Frontend

```bash
cd frontend
npm install
npm run dev
```

## Scripts

### Backend testing

```bash
pip install -r requirements-test.txt
pytest
pytest --cov=backend --cov-report=html
pytest -m unit
pytest -m integration
pytest -m e2e
pytest -m slow
```

### Frontend testing

```bash
cd frontend
npm run test
npm run test:ui
npm run test:coverage
npm run test:e2e
npm run test:e2e:ui
```

## API Endpoints

Core endpoints exposed by the backend:

- `POST /api/v1/sessions/start` to start a session
- `POST /api/v1/sessions/{session_id}/end` to close a session
- `POST /api/v1/sessions/{session_id}/message` to send a message over REST
- `GET /api/v1/history/{user_id}` to retrieve chat history
- `GET /health` for service health

## Notes

- The project is designed for real-time chat over WebSocket, but also supports a REST message flow for testing and integrations.
- The repository includes backend, frontend, unit, and end-to-end test coverage to support local development and validation.
