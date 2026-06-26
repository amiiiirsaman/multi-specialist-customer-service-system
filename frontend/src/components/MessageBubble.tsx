import { motion } from 'framer-motion'
import AgentAvatar from './AgentAvatar'

interface Message {
  id: string
  sessionId: string
  senderType: 'user' | 'agent'
  senderName: string
  content: string
  timestamp: string
  agentMetadata?: {
    type: string
    name: string
    role: string
    color: string
    avatar: string
  }
}

interface MessageBubbleProps {
  message: Message
}

// Remove thinking tags from displayed content
function cleanContent(content: string): string {
  return content.replace(/<thinking>[\s\S]*?<\/thinking>/gi, '').trim()
}

// Simple markdown rendering for common patterns
function renderMarkdown(text: string): JSX.Element[] {
  const lines = text.split('\n')
  return lines.map((line, lineIndex) => {
    // Process bold **text**
    let parts: (string | JSX.Element)[] = [line]
    
    // Handle bold
    const boldRegex = /\*\*(.+?)\*\*/g
    parts = parts.flatMap((part, partIndex) => {
      if (typeof part !== 'string') return [part]
      const result: (string | JSX.Element)[] = []
      let lastIndex = 0
      let match
      const regex = new RegExp(boldRegex.source, 'g')
      while ((match = regex.exec(part)) !== null) {
        if (match.index > lastIndex) {
          result.push(part.slice(lastIndex, match.index))
        }
        result.push(<strong key={`bold-${lineIndex}-${partIndex}-${match.index}`}>{match[1]}</strong>)
        lastIndex = match.index + match[0].length
      }
      if (lastIndex < part.length) {
        result.push(part.slice(lastIndex))
      }
      return result.length > 0 ? result : [part]
    })

    // Handle bullet points
    const trimmedLine = line.trim()
    if (trimmedLine.startsWith('- ') || trimmedLine.startsWith('* ')) {
      return (
        <div key={lineIndex} className="flex items-start gap-2 ml-2">
          <span className="text-current">•</span>
          <span>{parts.slice(0).map((p) => typeof p === 'string' ? p.replace(/^[-*]\s*/, '') : p)}</span>
        </div>
      )
    }

    return <div key={lineIndex}>{parts}</div>
  })
}

export default function MessageBubble({ message }: MessageBubbleProps) {
  const isUser = message.senderType === 'user'
  const displayContent = cleanContent(message.content)
  
  // Don't render if content is empty after cleaning
  if (!displayContent) return null
  
  const formatTime = (timestamp: string) => {
    return new Date(timestamp).toLocaleTimeString([], {
      hour: '2-digit',
      minute: '2-digit',
    })
  }
  
  return (
    <div
      className={`flex items-start gap-3 w-full ${
        isUser ? 'justify-end' : 'justify-start'
      }`}
    >
      {/* Agent Avatar - Left side */}
      {!isUser && message.agentMetadata && (
        <AgentAvatar
          name={message.senderName}
          avatar={message.agentMetadata.avatar}
          color={message.agentMetadata.color}
        />
      )}
      
      {/* Message content */}
      <div
        className={`max-w-[70%] flex flex-col ${
          isUser ? 'items-end' : 'items-start'
        }`}
      >
        {/* Sender name */}
        {!isUser && (
          <p className="text-xs font-medium text-gray-500 mb-1 ml-1">
            {message.senderName}
          </p>
        )}
        
        {/* Bubble */}
        <motion.div
          initial={{ scale: 0.95, opacity: 0 }}
          animate={{ scale: 1, opacity: 1 }}
          className={`rounded-2xl px-4 py-3 shadow-sm ${
            isUser
              ? 'bg-gradient-to-r from-blue-500 to-purple-600 text-white rounded-br-md'
              : 'bg-gray-100 text-gray-800 rounded-bl-md'
          }`}
        >
          <div className="whitespace-pre-wrap">{renderMarkdown(displayContent)}</div>
        </motion.div>
        
        {/* Timestamp */}
        <p
          className={`text-xs text-gray-400 mt-1 ${
            isUser ? 'mr-1' : 'ml-1'
          }`}
        >
          {formatTime(message.timestamp)}
        </p>
      </div>
      
      {/* User avatar - Right side */}
      {isUser && (
        <div className="w-10 h-10 bg-gradient-to-br from-blue-500 to-purple-600 rounded-full flex items-center justify-center text-white font-medium text-sm flex-shrink-0">
          {message.senderName ? message.senderName.charAt(0).toUpperCase() : 'U'}
        </div>
      )}
    </div>
  )
}
