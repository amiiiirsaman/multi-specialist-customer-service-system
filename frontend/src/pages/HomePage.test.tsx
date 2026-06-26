import { describe, it, expect, vi } from 'vitest'
import { render, screen, fireEvent, waitFor } from '../test/utils'
import HomePage from '../pages/HomePage'

// Mock the API
vi.mock('../services/api', () => ({
  sessionApi: {
    start: vi.fn().mockResolvedValue({
      session_id: 'test_session_123',
      token: 'test_token',
      expires_in: 3600,
      websocket_url: 'ws://localhost:8000/ws/test_session_123',
    }),
  },
}))

// Mock react-router-dom navigate
const mockNavigate = vi.fn()
vi.mock('react-router-dom', async () => {
  const actual = await vi.importActual('react-router-dom')
  return {
    ...actual,
    useNavigate: () => mockNavigate,
  }
})

describe('HomePage', () => {
  it('renders welcome message', () => {
    render(<HomePage />)
    
    expect(screen.getByText(/Multi-Specialist AI Support/i)).toBeInTheDocument()
  })

  it('renders name input field', () => {
    render(<HomePage />)
    
    const input = screen.getByPlaceholderText(/Enter your name/i)
    expect(input).toBeInTheDocument()
  })

  it('renders start chat button', () => {
    render(<HomePage />)
    
    const button = screen.getByRole('button', { name: /Start Chat/i })
    expect(button).toBeInTheDocument()
  })

  it('renders agent cards', () => {
    render(<HomePage />)
    
    // Use getAllByText since agent names may appear multiple times
    expect(screen.getAllByText(/Router Agent/i).length).toBeGreaterThan(0)
    expect(screen.getAllByText(/Account Specialist/i).length).toBeGreaterThan(0)
    expect(screen.getAllByText(/Fraud Prevention/i).length).toBeGreaterThan(0)
  })

  it('allows entering name', () => {
    render(<HomePage />)
    
    const input = screen.getByPlaceholderText(/Enter your name/i)
    fireEvent.change(input, { target: { value: 'Test User' } })
    
    expect(input).toHaveValue('Test User')
  })

  it('shows alert when starting chat without name', async () => {
    const alertMock = vi.spyOn(window, 'alert').mockImplementation(() => {})
    
    render(<HomePage />)
    
    const button = screen.getByRole('button', { name: /Start Chat/i })
    fireEvent.click(button)
    
    await waitFor(() => {
      expect(alertMock).toHaveBeenCalledWith('Please enter your name')
    })
    
    alertMock.mockRestore()
  })

  it('starts session and navigates to chat', async () => {
    render(<HomePage />)
    
    const input = screen.getByPlaceholderText(/Enter your name/i)
    fireEvent.change(input, { target: { value: 'Test User' } })
    
    const button = screen.getByRole('button', { name: /Start Chat/i })
    fireEvent.click(button)
    
    await waitFor(() => {
      expect(mockNavigate).toHaveBeenCalledWith('/chat/test_session_123')
    })
  })

  it('shows loading state when starting session', async () => {
    render(<HomePage />)
    
    const input = screen.getByPlaceholderText(/Enter your name/i)
    fireEvent.change(input, { target: { value: 'Test User' } })
    
    const button = screen.getByRole('button', { name: /Start Chat/i })
    fireEvent.click(button)
    
    // Button should show loading state
    await waitFor(() => {
      expect(screen.getByText(/Starting.../i)).toBeInTheDocument()
    })
  })

  it('renders features section', () => {
    render(<HomePage />)
    
    expect(screen.getByText(/Instant Routing/i)).toBeInTheDocument()
    expect(screen.getByText(/Sentiment Aware/i)).toBeInTheDocument()
    expect(screen.getByText(/Quality Assured/i)).toBeInTheDocument()
  })
})
