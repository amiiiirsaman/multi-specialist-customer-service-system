import { describe, it, expect, vi, beforeEach } from 'vitest'
import { render, screen, fireEvent, waitFor } from '../test/utils'
import ChatPage from '../pages/ChatPage'

// Mock WebSocket service
vi.mock('../services/websocket', () => ({
  default: {
    connect: vi.fn().mockResolvedValue(undefined),
    disconnect: vi.fn(),
    sendMessage: vi.fn(),
    addEventHandler: vi.fn(),
    removeEventHandler: vi.fn(),
    isConnected: vi.fn().mockReturnValue(true),
  },
  websocketService: {
    connect: vi.fn().mockResolvedValue(undefined),
    disconnect: vi.fn(),
    sendMessage: vi.fn(),
    addEventHandler: vi.fn(),
    removeEventHandler: vi.fn(),
    isConnected: vi.fn().mockReturnValue(true),
  },
}))

// Mock react-router-dom
const mockNavigate = vi.fn()
vi.mock('react-router-dom', async () => {
  const actual = await vi.importActual('react-router-dom')
  return {
    ...actual,
    useNavigate: () => mockNavigate,
    useParams: () => ({ sessionId: 'test_session_123' }),
  }
})

describe('ChatPage', () => {
  const preloadedState = {
    session: {
      sessionId: 'test_session_123',
      token: 'test_token',
      userId: 'user_123',
      userName: 'Test User',
      isConnected: true,
      isLoading: false,
      error: null,
    },
    messages: {
      messages: [],
      handoffs: [],
      currentSentiment: null,
      isAgentTyping: false,
      typingAgentName: null,
    },
    agents: {
      agents: {},
      currentAgent: null,
    },
  }

  beforeEach(() => {
    vi.clearAllMocks()
  })

  it('renders chat header', () => {
    render(<ChatPage />, { preloadedState })
    
    expect(screen.getAllByText(/Customer Support/i).length).toBeGreaterThan(0)
  })

  it('shows connection status', () => {
    render(<ChatPage />, { preloadedState })
    
    expect(screen.getByText(/Connected/i)).toBeInTheDocument()
  })

  it('renders message input', () => {
    render(<ChatPage />, { preloadedState })
    
    const input = screen.getByPlaceholderText(/Type your message/i)
    expect(input).toBeInTheDocument()
  })

  it('renders send button', () => {
    render(<ChatPage />, { preloadedState })
    
    // Find by role or by the Send icon presence
    const buttons = screen.getAllByRole('button')
    expect(buttons.length).toBeGreaterThan(0)
  })

  it('renders welcome message when no messages', () => {
    render(<ChatPage />, { preloadedState })
    
    expect(screen.getByText(/Welcome to Customer Support/i)).toBeInTheDocument()
  })

  it('allows typing in message input', () => {
    render(<ChatPage />, { preloadedState })
    
    const input = screen.getByPlaceholderText(/Type your message/i)
    fireEvent.change(input, { target: { value: 'Hello, I need help' } })
    
    expect(input).toHaveValue('Hello, I need help')
  })

  it('shows messages when present', () => {
    const stateWithMessages = {
      ...preloadedState,
      messages: {
        ...preloadedState.messages,
        messages: [
          {
            id: 'msg_1',
            sessionId: 'test_session_123',
            senderType: 'user' as const,
            senderName: 'Test User',
            content: 'Hello!',
            timestamp: new Date().toISOString(),
          },
          {
            id: 'msg_2',
            sessionId: 'test_session_123',
            senderType: 'agent' as const,
            senderName: 'Router',
            content: 'Hi! How can I help you?',
            timestamp: new Date().toISOString(),
            agentMetadata: {
              type: 'router',
              name: 'Router',
              role: 'Routing',
              color: '#8B5CF6',
              avatar: '🔀',
            },
          },
        ],
      },
    }

    render(<ChatPage />, { preloadedState: stateWithMessages })
    
    expect(screen.getByText('Hello!')).toBeInTheDocument()
    expect(screen.getByText('Hi! How can I help you?')).toBeInTheDocument()
  })

  it('shows typing indicator when agent is typing', () => {
    const stateWithTyping = {
      ...preloadedState,
      messages: {
        ...preloadedState.messages,
        isAgentTyping: true,
        typingAgentName: 'Account Specialist',
      },
    }

    render(<ChatPage />, { preloadedState: stateWithTyping })
    
    expect(screen.getByText(/Account Specialist is typing/i)).toBeInTheDocument()
  })

  it('navigates back when clicking back button', () => {
    render(<ChatPage />, { preloadedState })
    
    const buttons = screen.getAllByRole('button')
    const backButton = buttons[0] // First button should be back
    
    fireEvent.click(backButton)
    
    expect(mockNavigate).toHaveBeenCalledWith('/')
  })
})
