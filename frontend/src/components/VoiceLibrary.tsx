import { useState, useEffect, useRef } from 'react'
import './VoiceLibrary.css'

interface Voice {
  id: string
  name: string
  description: string
  language: string
  gender: string
  tags: string
  created_at: string
}

interface Props {
  onClose: () => void
}

function VoiceLibrary({ onClose }: Props) {
  const [voices, setVoices] = useState<Voice[]>([])
  const [loading, setLoading] = useState(false)
  const [uploading, setUploading] = useState(false)
  const [error, setError] = useState<string | null>(null)
  const [playingId, setPlayingId] = useState<string | null>(null)
  const fileInputRef = useRef<HTMLInputElement>(null)
  const audioRef = useRef<HTMLAudioElement>(null)

  useEffect(() => {
    fetchVoices()
    
    // Cleanup audio on unmount
    return () => {
      if (audioRef.current) {
        audioRef.current.pause()
        audioRef.current = null
      }
    }
  }, [])

  const fetchVoices = async () => {
    setLoading(true)
    setError(null)
    
    try {
      const response = await fetch('/api/v1/voices/')
      if (!response.ok) throw new Error('Failed to fetch voices')
      
      const data = await response.json()
      setVoices(data)
    } catch (err) {
      console.error('Failed to fetch voices:', err)
      setError('Failed to load voices')
    } finally {
      setLoading(false)
    }
  }

  const handleUpload = async (event: React.ChangeEvent<HTMLInputElement>) => {
    const file = event.target.files?.[0]
    if (!file) return

    setUploading(true)
    setError(null)

    try {
      const formData = new FormData()
      formData.append('audio_file', file)

      const response = await fetch('/api/v1/voices/?name=' + encodeURIComponent(file.name), {
        method: 'POST',
        body: formData
      })

      if (!response.ok) throw new Error('Upload failed')

      await fetchVoices()
      
      if (fileInputRef.current) {
        fileInputRef.current.value = ''
      }
    } catch (err) {
      console.error('Failed to upload voice:', err)
      setError('Failed to upload voice sample')
    } finally {
      setUploading(false)
    }
  }

  const handleDelete = async (voiceId: string) => {
    if (!confirm('Are you sure you want to delete this voice?')) return

    try {
      const response = await fetch(`/api/v1/voices/${voiceId}`, {
        method: 'DELETE'
      })

      if (!response.ok) throw new Error('Delete failed')

      await fetchVoices()
    } catch (err) {
      console.error('Failed to delete voice:', err)
      setError('Failed to delete voice')
    }
  }

  const handlePreview = async (voiceId: string) => {
    try {
      // Stop current playback if any
      if (audioRef.current) {
        audioRef.current.pause()
        audioRef.current.currentTime = 0
      }

      // If clicking the same voice, toggle playback
      if (playingId === voiceId) {
        setPlayingId(null)
        return
      }

      // Create new audio element and play
      const audio = new Audio(`/api/v1/voices/${voiceId}/preview`)
      audioRef.current = audio
      
      setPlayingId(voiceId)

      audio.onended = () => {
        setPlayingId(null)
      }

      audio.onerror = () => {
        console.error('Failed to play audio')
        setError('Failed to play voice preview')
        setPlayingId(null)
      }

      await audio.play()
    } catch (err) {
      console.error('Failed to preview voice:', err)
      setError('Failed to play voice preview')
      setPlayingId(null)
    }
  }

  return (
    <div className="voice-library-overlay">
      <div className="voice-library-modal">
        <div className="voice-library-header">
          <h2>🎙️ Voice Library</h2>
          <button className="close-button" onClick={onClose}>✕</button>
        </div>

        {error && (
          <div className="error-message">
            {error}
            <button onClick={() => setError(null)}>✕</button>
          </div>
        )}

        <div className="voice-library-content">
          <div className="upload-section">
            <input
              ref={fileInputRef}
              type="file"
              accept="audio/*"
              onChange={handleUpload}
              style={{ display: 'none' }}
              disabled={uploading}
            />
            <button
              className="upload-button"
              onClick={() => fileInputRef.current?.click()}
              disabled={uploading}
            >
              {uploading ? '⏳ Uploading...' : '📤 Upload Voice Sample'}
            </button>
            <p className="upload-hint">
              Upload a 10-30 second audio sample in MP3, WAV, or other format
            </p>
          </div>

          <div className="voices-list">
            {loading ? (
              <div className="loading">Loading voices...</div>
            ) : voices.length === 0 ? (
              <div className="empty-state">
                <p>No voices yet. Upload your first voice sample!</p>
              </div>
            ) : (
              voices.map((voice) => (
                <div key={voice.id} className="voice-card">
                  <div className="voice-icon">🗣️</div>
                  <div className="voice-info">
                    <h3>{voice.name}</h3>
                    {voice.description && <p className="voice-description">{voice.description}</p>}
                    <div className="voice-meta">
                      <span className="voice-badge">{voice.language}</span>
                      {voice.gender && <span className="voice-badge">{voice.gender}</span>}
                    </div>
                  </div>
                  <div className="voice-actions">
                    <button
                      className={`action-button preview ${playingId === voice.id ? 'playing' : ''}`}
                      onClick={() => handlePreview(voice.id)}
                      title={playingId === voice.id ? 'Stop preview' : 'Preview voice'}
                    >
                      {playingId === voice.id ? '⏸️' : '▶️'}
                    </button>
                    <button
                      className="action-button delete"
                      onClick={() => handleDelete(voice.id)}
                      title="Delete voice"
                    >
                      🗑️
                    </button>
                  </div>
                </div>
              ))
            )}
          </div>
        </div>
      </div>
    </div>
  )
}

export default VoiceLibrary
