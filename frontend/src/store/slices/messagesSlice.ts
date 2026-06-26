import { createSlice, PayloadAction } from '@reduxjs/toolkit'

export interface SentimentData {
  sentiment: 'positive' | 'neutral' | 'negative'
  score: number
  emotion: string
  urgency: string
}

export interface AgentMetadata {
  type: string
  name: string
  role: string
  color: string
  avatar: string
}

export interface Message {
  id: string
  sessionId: string
  senderType: 'user' | 'agent' | 'system'
  senderName: string
  content: string
  timestamp: string
  sequence?: number  // Sequence number for ordering
  agentMetadata?: AgentMetadata
  sentiment?: SentimentData
}

export interface HandoffEvent {
  id: string
  fromAgent: string
  toAgent: string
  reason: string
  timestamp: string
  sequence?: number  // Sequence number for ordering
}

export interface MessagesState {
  messages: Message[]
  handoffs: HandoffEvent[]
  currentSentiment: SentimentData | null
  isAgentTyping: boolean
  typingAgentName: string | null
  messageSequence: number  // Counter for message ordering
}

const initialState: MessagesState = {
  messages: [],
  handoffs: [],
  currentSentiment: null,
  isAgentTyping: false,
  typingAgentName: null,
  messageSequence: 0,
}

const messagesSlice = createSlice({
  name: 'messages',
  initialState,
  reducers: {
    addMessage: (state, action: PayloadAction<Message>) => {
      state.messageSequence += 1
      state.messages.push({ ...action.payload, sequence: state.messageSequence })
    },
    addHandoff: (state, action: PayloadAction<HandoffEvent>) => {
      state.messageSequence += 1
      state.handoffs.push({ ...action.payload, sequence: state.messageSequence })
    },
    updateSentiment: (state, action: PayloadAction<SentimentData>) => {
      state.currentSentiment = action.payload
    },
    setAgentTyping: (state, action: PayloadAction<{ isTyping: boolean; agentName: string | null }>) => {
      state.isAgentTyping = action.payload.isTyping
      state.typingAgentName = action.payload.agentName
    },
    clearMessages: (state) => {
      state.messages = []
      state.handoffs = []
      state.currentSentiment = null
      state.isAgentTyping = false
      state.typingAgentName = null
      state.messageSequence = 0
    },
  },
})

export const { addMessage, addHandoff, updateSentiment, setAgentTyping, clearMessages } = messagesSlice.actions
export default messagesSlice.reducer
