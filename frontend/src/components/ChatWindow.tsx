import { useRef, useEffect } from 'react'
import { motion, AnimatePresence } from 'framer-motion'
import MessageBubble from './MessageBubble'
import HandoffIndicator from './HandoffIndicator'
import TypingIndicator from './TypingIndicator'

interface Message {
  id: string
  sessionId: string
  senderType: 'user' | 'agent'
  senderName: string
  content: string
  timestamp: string
  sequence?: number  // Sequence number for ordering
  agentMetadata?: {
    type: string
    name: string
    role: string
    color: string
    avatar: string
  }
}

interface Handoff {
  id: string
  fromAgent: string
  toAgent: string
  reason: string
  timestamp: string
  sequence?: number  // Sequence number for ordering
}

interface ChatWindowProps {
  messages: Message[]
  handoffs: Handoff[]
  isAgentTyping: boolean
  typingAgentName: string | null
}

export default function ChatWindow({
  messages,
  handoffs,
  isAgentTyping,
  typingAgentName,
}: ChatWindowProps) {
  const scrollRef = useRef<HTMLDivElement>(null)
  
  // Auto-scroll to bottom when new messages arrive
  useEffect(() => {
    if (scrollRef.current) {
      scrollRef.current.scrollTop = scrollRef.current.scrollHeight
    }
  }, [messages, isAgentTyping])
  
  // Merge messages and handoffs by sequence/timestamp
  // Messages use sequence numbers for reliable ordering
  // Handoffs are interleaved based on timestamp relative to messages
  const timelineItems = [
    ...messages.map(m => ({ 
      type: 'message' as const, 
      data: m, 
      sequence: m.sequence || 0,
      timestamp: new Date(m.timestamp).getTime() 
    })),
    ...handoffs.map(h => ({ 
      type: 'handoff' as const, 
      data: h, 
      sequence: h.sequence || 0,
      timestamp: new Date(h.timestamp).getTime() 
    })),
  ].sort((a, b) => {
    // Both messages and handoffs now share the same sequence counter
    // so we can simply sort by sequence number
    if (a.sequence > 0 && b.sequence > 0) {
      return a.sequence - b.sequence
    }
    // Fallback to timestamp for items without sequence
    return a.timestamp - b.timestamp
  })
  
  return (
    <div
      ref={scrollRef}
      className="flex-1 overflow-y-auto px-4 py-6 space-y-4"
    >
      {/* Welcome message */}
      {messages.length === 0 && (
        <motion.div
          initial={{ opacity: 0, y: 20 }}
          animate={{ opacity: 1, y: 0 }}
          className="text-center py-12"
        >
          <div className="text-6xl mb-4">👋</div>
          <h2 className="text-xl font-semibold text-gray-800 mb-2">
            Welcome to Customer Support
          </h2>
          <p className="text-gray-500 max-w-md mx-auto">
            Hi there! I'm your AI assistant. How can I help you today?
            Our team of specialist agents is ready to assist with any questions.
          </p>
        </motion.div>
      )}
      
      {/* Timeline items */}
      <AnimatePresence mode="popLayout">
        {timelineItems.map((item) => (
          <motion.div
            key={item.type === 'message' ? item.data.id : item.data.id}
            initial={{ opacity: 0, y: 20 }}
            animate={{ opacity: 1, y: 0 }}
            exit={{ opacity: 0, scale: 0.95 }}
            transition={{ duration: 0.2 }}
          >
            {item.type === 'message' ? (
              <MessageBubble message={item.data} />
            ) : (
              <HandoffIndicator handoff={item.data} />
            )}
          </motion.div>
        ))}
      </AnimatePresence>
      
      {/* Typing indicator */}
      <AnimatePresence>
        {isAgentTyping && (
          <motion.div
            initial={{ opacity: 0, y: 10 }}
            animate={{ opacity: 1, y: 0 }}
            exit={{ opacity: 0, y: -10 }}
          >
            <TypingIndicator agentName={typingAgentName} />
          </motion.div>
        )}
      </AnimatePresence>
    </div>
  )
}
