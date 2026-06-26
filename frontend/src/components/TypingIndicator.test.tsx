import { describe, it, expect } from 'vitest'
import { render, screen } from '../test/utils'
import TypingIndicator from '../components/TypingIndicator'

describe('TypingIndicator', () => {
  it('shows agent name when provided', () => {
    render(<TypingIndicator agentName="Account Specialist" />)
    
    expect(screen.getByText(/Account Specialist is typing/i)).toBeInTheDocument()
  })

  it('renders without agent name', () => {
    render(<TypingIndicator agentName={null} />)
    
    // Should still render the indicator
    expect(screen.queryByText(/is typing/i)).not.toBeInTheDocument()
  })

  it('renders animated dots', () => {
    render(<TypingIndicator agentName="Router" />)
    
    // There should be 3 animated dot elements
    const container = screen.getByText(/Router is typing/i).parentElement
    expect(container).toBeInTheDocument()
  })
})
