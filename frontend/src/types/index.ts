// API Types
export interface SessionStartRequest {
  user_id: string
  user_name: string
  channel: 'web' | 'mobile' | 'api'
}

export interface SessionStartResponse {
  session_id: string
  token: string
  expires_in: number
  websocket_url: string
}

export interface SessionEndResponse {
  message: string
  session_id: string
  duration_seconds: number
  message_count: number
}

export interface AgentMetadata {
  type: string
  name: string
  role: string
  color: string
  avatar: string
}

export interface SentimentData {
  sentiment: 'positive' | 'neutral' | 'negative'
  score: number
  emotion: string
  urgency: string
  tone_indicators?: string[]
  recommended_approach?: string
}

export interface MessageResponse {
  message_id: string
  session_id: string
  agent_name: string
  agent_metadata: AgentMetadata
  content: string
  sentiment?: SentimentData
  timestamp: string
}

// WebSocket Event Types
export interface WSAgentMessage {
  event: 'agent_message'
  agent_name: string
  agent_avatar: string
  agent_color: string
  text: string
  message_id: string
  timestamp: string
}

export interface WSAgentTyping {
  event: 'agent_typing'
  agent_name: string
  is_typing: boolean
  timestamp: string
}

export interface WSAgentHandoff {
  event: 'agent_handoff'
  from_agent: string
  to_agent: string
  reason: string
  timestamp: string
}

export interface WSSentimentUpdate {
  event: 'sentiment_update'
  sentiment: string
  score: number
  emotion: string
  urgency: string
  timestamp: string
}

export interface WSError {
  event: 'error'
  code: string
  message: string
  timestamp: string
}

export interface WSConnected {
  event: 'connected'
  session_id: string
  timestamp: string
}

export type WSEvent = 
  | WSAgentMessage 
  | WSAgentTyping 
  | WSAgentHandoff 
  | WSSentimentUpdate 
  | WSError 
  | WSConnected
