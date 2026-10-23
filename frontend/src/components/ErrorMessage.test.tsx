import { describe, it, expect, vi } from 'vitest'
import { render, screen } from '@testing-library/react'
import userEvent from '@testing-library/user-event'
import ErrorMessage from './ErrorMessage'

describe('ErrorMessage Component', () => {
  it('renders error message correctly', () => {
    render(
      <ErrorMessage 
        message="Test error message" 
        onDismiss={() => {}} 
      />
    )
    
    expect(screen.getByText('Test error message')).toBeInTheDocument()
  })

  it('calls onDismiss when close button clicked', async () => {
    const handleDismiss = vi.fn()
    const user = userEvent.setup()
    
    render(
      <ErrorMessage 
        message="Test error" 
        onDismiss={handleDismiss} 
      />
    )
    
    const closeButton = screen.getByRole('button', { name: /dismiss/i })
    await user.click(closeButton)
    
    expect(handleDismiss).toHaveBeenCalledTimes(1)
  })

  it('renders with error type by default', () => {
    render(
      <ErrorMessage 
        message="Error" 
        onDismiss={() => {}} 
      />
    )
    
    expect(screen.getByRole('alert')).toHaveClass('error-message-error')
  })
})
