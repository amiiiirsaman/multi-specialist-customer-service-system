import { describe, it, expect } from 'vitest'
import { render, screen } from '../test/utils'
import AgentAvatar from '../components/AgentAvatar'

describe('AgentAvatar', () => {
  it('renders avatar emoji', () => {
    render(<AgentAvatar name="Router" avatar="🔀" color="#8B5CF6" />)
    
    expect(screen.getByText('🔀')).toBeInTheDocument()
  })

  it('renders with correct color', () => {
    render(<AgentAvatar name="Account" avatar="👤" color="#3B82F6" />)
    
    const avatar = screen.getByText('👤').parentElement
    expect(avatar).toHaveStyle({ backgroundColor: '#3B82F6' })
  })

  it('renders small size', () => {
    render(<AgentAvatar name="Test" avatar="🤖" color="#000" size="sm" />)
    
    const avatar = screen.getByText('🤖').parentElement
    expect(avatar).toHaveClass('w-8', 'h-8')
  })

  it('renders medium size by default', () => {
    render(<AgentAvatar name="Test" avatar="🤖" color="#000" />)
    
    const avatar = screen.getByText('🤖').parentElement
    expect(avatar).toHaveClass('w-10', 'h-10')
  })

  it('renders large size', () => {
    render(<AgentAvatar name="Test" avatar="🤖" color="#000" size="lg" />)
    
    const avatar = screen.getByText('🤖').parentElement
    expect(avatar).toHaveClass('w-14', 'h-14')
  })

  it('has title attribute with agent name', () => {
    render(<AgentAvatar name="Account Specialist" avatar="👤" color="#000" />)
    
    const avatar = screen.getByText('👤').parentElement
    expect(avatar).toHaveAttribute('title', 'Account Specialist')
  })
})
