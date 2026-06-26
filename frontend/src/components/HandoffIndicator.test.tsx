import { describe, it, expect } from 'vitest'
import { render, screen } from '../test/utils'
import HandoffIndicator from '../components/HandoffIndicator'

describe('HandoffIndicator', () => {
  const handoff = {
    id: 'handoff_1',
    fromAgent: 'Router',
    toAgent: 'Account Specialist',
    reason: 'Account-related query',
    timestamp: '2024-01-01T10:00:00Z',
  }

  it('renders from agent name', () => {
    render(<HandoffIndicator handoff={handoff} />)
    
    expect(screen.getByText('Router')).toBeInTheDocument()
  })

  it('renders to agent name', () => {
    render(<HandoffIndicator handoff={handoff} />)
    
    expect(screen.getByText('Account Specialist')).toBeInTheDocument()
  })
})
