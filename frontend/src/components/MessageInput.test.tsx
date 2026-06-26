import { describe, it, expect, vi } from 'vitest'
import { render, screen, fireEvent } from '../test/utils'
import MessageInput from '../components/MessageInput'

describe('MessageInput', () => {
  const defaultProps = {
    value: '',
    onChange: vi.fn(),
    onSend: vi.fn(),
    disabled: false,
    placeholder: 'Type your message...',
  }

  it('renders input field', () => {
    render(<MessageInput {...defaultProps} />)
    
    const input = screen.getByPlaceholderText('Type your message...')
    expect(input).toBeInTheDocument()
  })

  it('renders send button', () => {
    render(<MessageInput {...defaultProps} />)
    
    const buttons = screen.getAllByRole('button')
    expect(buttons.length).toBeGreaterThan(0)
  })

  it('calls onChange when typing', () => {
    const onChange = vi.fn()
    render(<MessageInput {...defaultProps} onChange={onChange} />)
    
    const input = screen.getByPlaceholderText('Type your message...')
    fireEvent.change(input, { target: { value: 'Hello' } })
    
    expect(onChange).toHaveBeenCalledWith('Hello')
  })

  it('calls onSend when clicking send button', () => {
    const onSend = vi.fn()
    render(<MessageInput {...defaultProps} value="Hello" onSend={onSend} />)
    
    const buttons = screen.getAllByRole('button')
    const sendButton = buttons[buttons.length - 1] // Last button is send
    
    fireEvent.click(sendButton)
    
    expect(onSend).toHaveBeenCalled()
  })

  it('calls onSend when pressing Enter', () => {
    const onSend = vi.fn()
    render(<MessageInput {...defaultProps} value="Hello" onSend={onSend} />)
    
    const input = screen.getByPlaceholderText('Type your message...')
    fireEvent.keyDown(input, { key: 'Enter', shiftKey: false })
    
    expect(onSend).toHaveBeenCalled()
  })

  it('does not call onSend when pressing Shift+Enter', () => {
    const onSend = vi.fn()
    render(<MessageInput {...defaultProps} value="Hello" onSend={onSend} />)
    
    const input = screen.getByPlaceholderText('Type your message...')
    fireEvent.keyDown(input, { key: 'Enter', shiftKey: true })
    
    expect(onSend).not.toHaveBeenCalled()
  })

  it('disables input when disabled prop is true', () => {
    render(<MessageInput {...defaultProps} disabled={true} />)
    
    const input = screen.getByPlaceholderText('Type your message...')
    expect(input).toBeDisabled()
  })

  it('disables send button when disabled or value is empty', () => {
    render(<MessageInput {...defaultProps} value="" />)
    
    const buttons = screen.getAllByRole('button')
    const sendButton = buttons[buttons.length - 1]
    
    expect(sendButton).toBeDisabled()
  })

  it('shows help text', () => {
    render(<MessageInput {...defaultProps} />)
    
    expect(screen.getByText(/Press Enter to send/i)).toBeInTheDocument()
  })
})
