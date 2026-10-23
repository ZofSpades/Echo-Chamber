import { describe, it, expect } from 'vitest'
import { render, screen } from '@testing-library/react'
import LoadingSpinner from './LoadingSpinner'

describe('LoadingSpinner Component', () => {
  it('renders with default props', () => {
    const { container } = render(<LoadingSpinner />)
    expect(container.querySelector('.spinner')).toBeInTheDocument()
  })

  it('renders text when provided', () => {
    render(<LoadingSpinner text="Loading data..." />)
    expect(screen.getByText('Loading data...')).toBeInTheDocument()
  })

  it('renders correct size class', () => {
    const { container, rerender } = render(<LoadingSpinner size="small" />)
    expect(container.querySelector('.spinner.small')).toBeInTheDocument()
    
    rerender(<LoadingSpinner size="large" />)
    expect(container.querySelector('.spinner.large')).toBeInTheDocument()
  })

  it('renders fullscreen mode', () => {
    const { container } = render(<LoadingSpinner fullscreen={true} />)
    expect(container.querySelector('.loading-spinner-fullscreen')).toBeInTheDocument()
  })

  it('renders inline mode by default', () => {
    const { container } = render(<LoadingSpinner fullscreen={false} />)
    expect(container.querySelector('.loading-spinner-inline')).toBeInTheDocument()
  })
})
