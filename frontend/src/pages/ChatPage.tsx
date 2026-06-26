import { useEffect, useRef, useState, useCallback } from 'react'
import { useParams, useNavigate } from 'react-router-dom'
import { useSelector, useDispatch } from 'react-redux'
import { motion, AnimatePresence } from 'framer-motion'
import { Send, ArrowLeft, X } from 'lucide-react'
import type { RootState } from '../store'
import { addMessage, addHandoff, updateSentiment, setAgentTyping, clearMessages } from '../store/slices/messagesSlice'
import { setConnected, endSession } from '../store/slices/sessionSlice'
import { setCurrentAgent } from '../store/slices/agentsSlice'
import websocketService from '../services/websocket'
import type { WSEvent, SentimentData } from '../types'
import ChatWindow from '../components/ChatWindow'
import MessageInput from '../components/MessageInput'
import SentimentBadge from '../components/SentimentBadge'
import HandoffIndicator from '../components/HandoffIndicator'

export default function ChatPage() {
  const { sessionId } = useParams<{ sessionId: string }>()
  const navigate = useNavigate()
  const dispatch = useDispatch()
  
  const session = useSelector((state: RootState) => state.session)
  const messages = useSelector((state: RootState) => state.messages)
  const agents = useSelector((state: RootState) => state.agents)
  
  const [inputText, setInputText] = useState('')
  const [isSending, setIsSending] = useState(false)
  
  const handleWebSocketEvent = useCallback((event: WSEvent) => {
    switch (event.event) {
      case 'connected':
        dispatch(setConnected(true))
        break
        
      case 'agent_message':
        dispatch(addMessage({
          id: event.message_id,
          sessionId: sessionId || '',
          senderType: 'agent',
          senderName: event.agent_name,
          content: event.text,
          timestamp: event.timestamp,
          agentMetadata: {
            type: 'agent',
            name: event.agent_name,
            role: '',
            color: event.agent_color,
            avatar: event.agent_avatar,
          },
        }))
        dispatch(setAgentTyping({ isTyping: false, agentName: null }))
        setIsSending(false)
        break
        
      case 'agent_typing':
        dispatch(setAgentTyping({
          isTyping: event.is_typing,
          agentName: event.is_typing ? event.agent_name : null,
        }))
        break
        
      case 'agent_handoff':
        dispatch(addHandoff({
          id: `handoff_${Date.now()}`,
          fromAgent: event.from_agent,
          toAgent: event.to_agent,
          reason: event.reason,
          timestamp: event.timestamp,
        }))
        break
        
      case 'sentiment_update':
        dispatch(updateSentiment({
          sentiment: event.sentiment as SentimentData['sentiment'],
          score: event.score,
          emotion: event.emotion,
          urgency: event.urgency,
        }))
        break
        
      case 'error':
        console.error('WebSocket error:', event.code, event.message)
        setIsSending(false)
        break
    }
  }, [dispatch, sessionId])
  
  useEffect(() => {
    if (sessionId && session.token) {
      websocketService.addEventHandler(handleWebSocketEvent)
      websocketService.connect(sessionId, session.token)
        .catch(error => console.error('Failed to connect:', error))
      
      return () => {
        websocketService.removeEventHandler(handleWebSocketEvent)
        websocketService.disconnect()
      }
    }
  }, [sessionId, session.token, handleWebSocketEvent])
  
  const handleSendMessage = () => {
    if (!inputText.trim() || isSending) return
    
    // Add user message to local state
    dispatch(addMessage({
      id: `user_${Date.now()}`,
      sessionId: sessionId || '',
      senderType: 'user',
      senderName: session.userName || 'You',
      content: inputText,
      timestamp: new Date().toISOString(),
    }))
    
    // Send via WebSocket
    websocketService.sendMessage(inputText)
    setIsSending(true)
    setInputText('')
  }
  
  const handleEndChat = () => {
    websocketService.disconnect()
    dispatch(clearMessages())
    dispatch(endSession())
    navigate('/')
  }
  
  return (
    <div className="flex flex-col h-screen bg-gray-50">
      {/* Header */}
      <header className="bg-white border-b px-4 py-3 flex items-center justify-between">
        <div className="flex items-center space-x-4">
          <button
            onClick={() => navigate('/')}
            className="p-2 hover:bg-gray-100 rounded-full transition-colors"
          >
            <ArrowLeft className="w-5 h-5 text-gray-600" />
          </button>
          <div>
            <h1 className="font-semibold text-gray-800">Customer Support</h1>
            <p className="text-sm text-gray-500">
              {session.isConnected ? 'Connected' : 'Connecting...'}
            </p>
          </div>
        </div>
        
        <div className="flex items-center space-x-4">
          {messages.currentSentiment && (
            <SentimentBadge sentiment={messages.currentSentiment} />
          )}
          <button
            onClick={handleEndChat}
            className="p-2 hover:bg-red-50 text-red-500 rounded-full transition-colors"
            title="End chat"
          >
            <X className="w-5 h-5" />
          </button>
        </div>
      </header>
      
      {/* Chat Window */}
      <ChatWindow
        messages={messages.messages}
        handoffs={messages.handoffs}
        isAgentTyping={messages.isAgentTyping}
        typingAgentName={messages.typingAgentName}
      />
      
      {/* Input */}
      <MessageInput
        value={inputText}
        onChange={setInputText}
        onSend={handleSendMessage}
        disabled={!session.isConnected || isSending}
        placeholder={isSending ? 'Waiting for response...' : 'Type your message...'}
      />
    </div>
  )
}
