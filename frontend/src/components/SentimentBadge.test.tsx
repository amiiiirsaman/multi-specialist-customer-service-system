import { describe, it, expect } from 'vitest'
import { render, screen } from '../test/utils'
import SentimentBadge from '../components/SentimentBadge'

describe('SentimentBadge', () => {
  it('renders positive sentiment', () => {
    const sentiment = {
      sentiment: 'positive' as const,
      score: 0.8,
      emotion: 'happy',
      urgency: 'low',
    }

    render(<SentimentBadge sentiment={sentiment} />)
    
    expect(screen.getByText('happy')).toBeInTheDocument()
  })

  it('renders neutral sentiment', () => {
    const sentiment = {
      sentiment: 'neutral' as const,
      score: 0.1,
      emotion: 'inquiring',
      urgency: 'low',
    }

    render(<SentimentBadge sentiment={sentiment} />)
    
    expect(screen.getByText('inquiring')).toBeInTheDocument()
  })

  it('renders negative sentiment', () => {
    const sentiment = {
      sentiment: 'negative' as const,
      score: -0.7,
      emotion: 'frustrated',
      urgency: 'medium',
    }

    render(<SentimentBadge sentiment={sentiment} />)
    
    expect(screen.getByText('frustrated')).toBeInTheDocument()
  })

  it('shows urgent indicator for high urgency', () => {
    const sentiment = {
      sentiment: 'negative' as const,
      score: -0.9,
      emotion: 'panicked',
      urgency: 'high',
    }

    render(<SentimentBadge sentiment={sentiment} />)
    
    expect(screen.getByText(/Urgent/i)).toBeInTheDocument()
  })

  it('does not show urgent indicator for low urgency', () => {
    const sentiment = {
      sentiment: 'positive' as const,
      score: 0.5,
      emotion: 'satisfied',
      urgency: 'low',
    }

    render(<SentimentBadge sentiment={sentiment} />)
    
    expect(screen.queryByText(/Urgent/i)).not.toBeInTheDocument()
  })
})
