import { describe, it, expect } from 'vitest'
import { render, screen } from '../test/utils'
import MessageBubble from '../components/MessageBubble'

describe('MessageBubble', () => {
  const userMessage = {
    id: 'msg_1',
    sessionId: 'session_123',
    senderType: 'user' as const,
    senderName: 'Test User',
    content: 'Hello, I need help with my account',
    timestamp: '2024-01-01T10:00:00Z',
  }

  const agentMessage = {
    id: 'msg_2',
    sessionId: 'session_123',
    senderType: 'agent' as const,
    senderName: 'Account Specialist',
    content: 'I can help you with that!',
    timestamp: '2024-01-01T10:00:05Z',
    agentMetadata: {
      type: 'account_specialist',
      name: 'Account Specialist',
      role: 'Account Management',
      color: '#3B82F6',
      avatar: '👤',
    },
  }

  it('renders user message content', () => {
    render(<MessageBubble message={userMessage} />)
    
    expect(screen.getByText('Hello, I need help with my account')).toBeInTheDocument()
  })

  it('renders agent message content', () => {
    render(<MessageBubble message={agentMessage} />)
    
    expect(screen.getByText('I can help you with that!')).toBeInTheDocument()
  })

  it('shows agent name for agent messages', () => {
    render(<MessageBubble message={agentMessage} />)
    
    expect(screen.getByText('Account Specialist')).toBeInTheDocument()
  })

  it('shows timestamp', () => {
    render(<MessageBubble message={userMessage} />)
    
    // Should show formatted time (timezone may vary)
    expect(screen.getByText(/\d{1,2}:\d{2}\s*(AM|PM)?/i)).toBeInTheDocument()
  })

  it('shows user avatar for user messages', () => {
    render(<MessageBubble message={userMessage} />)
    
    expect(screen.getByText('You')).toBeInTheDocument()
  })
})
