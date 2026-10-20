import { useEffect, useRef, memo } from 'react'
import './AudioWaveform.css'

interface Props {
  isRecording: boolean
}

function AudioWaveform({ isRecording }: Props) {
  const canvasRef = useRef<HTMLCanvasElement>(null)
  const animationFrameRef = useRef<number>()

  useEffect(() => {
    if (!isRecording || !canvasRef.current) return

    const canvas = canvasRef.current
    const ctx = canvas.getContext('2d')
    if (!ctx) return

    const width = canvas.width
    const height = canvas.height
    const bars = 20
    const barWidth = width / bars
    const centerY = height / 2

    const draw = () => {
      ctx.clearRect(0, 0, width, height)
      ctx.fillStyle = '#667eea'

      for (let i = 0; i < bars; i++) {
        const barHeight = Math.random() * height * 0.6 + height * 0.1
        const x = i * barWidth + barWidth / 4
        const y = centerY - barHeight / 2

        ctx.fillRect(x, y, barWidth / 2, barHeight)
      }

      animationFrameRef.current = requestAnimationFrame(draw)
    }

    draw()

    return () => {
      if (animationFrameRef.current) {
        cancelAnimationFrame(animationFrameRef.current)
      }
    }
  }, [isRecording])

  if (!isRecording) return null

  return (
    <div className="audio-waveform-container">
      <canvas
        ref={canvasRef}
        width={300}
        height={60}
        className="audio-waveform-canvas"
      />
      <p className="recording-text">Recording...</p>
    </div>
  )
}

export default memo(AudioWaveform)
