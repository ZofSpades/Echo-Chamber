import { describe, it, expect } from 'vitest'
import { render, screen } from '@testing-library/react'
import AudioWaveform from './AudioWaveform'

describe('AudioWaveform', () => {
  it('renders nothing when not recording', () => {
    const { container } = render(<AudioWaveform isRecording={false} />)
    expect(container.firstChild).toBeNull()
  })

  it('renders waveform when recording', () => {
    render(<AudioWaveform isRecording={true} />)
    const canvas = screen.getByRole('img', { hidden: true })
    expect(canvas).toBeInTheDocument()
    expect(canvas.tagName).toBe('CANVAS')
  })

  it('displays recording text when recording', () => {
    render(<AudioWaveform isRecording={true} />)
    expect(screen.getByText('Recording...')).toBeInTheDocument()
  })

  it('renders canvas with correct dimensions', () => {
    render(<AudioWaveform isRecording={true} />)
    const canvas = screen.getByRole('img', { hidden: true }) as HTMLCanvasElement
    expect(canvas.width).toBe(300)
    expect(canvas.height).toBe(60)
  })

  it('has correct CSS class on container', () => {
    const { container } = render(<AudioWaveform isRecording={true} />)
    const waveformContainer = container.querySelector('.audio-waveform-container')
    expect(waveformContainer).toBeInTheDocument()
  })

  it('renders canvas with correct CSS class', () => {
    render(<AudioWaveform isRecording={true} />)
    const canvas = screen.getByRole('img', { hidden: true })
    expect(canvas).toHaveClass('audio-waveform-canvas')
  })
})
