import { useState, useEffect, useRef } from 'react'
import LoadingSpinner from './LoadingSpinner'
import ErrorMessage from './ErrorMessage'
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
  const audioRef = useRef<HTMLAudioElement | null>(null)

  useEffect(() => {
    fetchVoices()
    
    // Cleanup audio on unmount
    return () => {
      if (audioRef.current) {
        audioRef.current.pause()
      }
    }
  }, [])

  const fetchVoices = async () => {
    setLoading(true)
    setError(null)
    
    try {
      const response = await fetch('/api/v1/voices/')
      if (!response.ok) {
        throw new Error('Unable to load voice library. Please try again.')
      }
      
      const data = await response.json()
      setVoices(data)
    } catch (err: any) {
      setError(err.message || 'Unable to connect to server. Please check your connection.')
    } finally {
      setLoading(false)
    }
  }

  const handleUpload = async (event: React.ChangeEvent<HTMLInputElement>) => {
    const file = event.target.files?.[0]
    if (!file) return

    // Validate file size (max 10MB)
    if (file.size > 10 * 1024 * 1024) {
      setError('File size must be less than 10MB')
      return
    }

    // Validate file type
    const validTypes = ['audio/mpeg', 'audio/wav', 'audio/ogg', 'audio/webm', 'audio/mp4', 'audio/flac']
    if (!validTypes.includes(file.type) && !file.name.match(/\.(mp3|wav|ogg|webm|m4a|flac)$/i)) {
      setError('Please upload a valid audio file (MP3, WAV, OGG, WebM, M4A, or FLAC)')
      return
    }

    setUploading(true)
    setError(null)

    try {
      const formData = new FormData()
      formData.append('audio_file', file)

      const response = await fetch('/api/v1/voices/?name=' + encodeURIComponent(file.name), {
        method: 'POST',
        body: formData
      })

      if (!response.ok) {
        const errorData = await response.json().catch(() => ({}))
        throw new Error(errorData.detail || 'Upload failed. Please try again.')
      }

      await fetchVoices()
      
      if (fileInputRef.current) {
        fileInputRef.current.value = ''
      }
    } catch (err: any) {
      setError(err.message || 'Failed to upload voice. Please try again.')
    } finally {
      setUploading(false)
    }
  }

  const handleDelete = async (voiceId: string) => {
    if (!confirm('Are you sure you want to delete this voice?')) return

    setError(null)
    
    try {
      const response = await fetch(`/api/v1/voices/${voiceId}`, {
        method: 'DELETE'
      })

      if (!response.ok) {
        const errorData = await response.json().catch(() => ({}))
        throw new Error(errorData.detail || 'Unable to delete voice. Please try again.')
      }

      await fetchVoices()
    } catch (err: any) {
      setError(err.message || 'Unable to delete voice. Please try again.')
    }
  }

  const handlePreview = async (voiceId: string) => {
    setError(null)
    
    try {
      // If clicking the same voice that's playing, stop it
      if (playingId === voiceId && audioRef.current) {
        audioRef.current.pause()
        audioRef.current.currentTime = 0
        setPlayingId(null)
        return
      }

      // Stop any currently playing audio
      if (audioRef.current) {
        audioRef.current.pause()
        audioRef.current.currentTime = 0
        audioRef.current.src = '' // Clear source to prevent memory leak
      }

      // Create new audio element
      const audio = new Audio(`/api/v1/voices/${voiceId}/preview`)
      
      audio.onended = () => {
        setPlayingId(null)
        audioRef.current = null
      }

      audio.onerror = () => {
        setError('Unable to play voice preview. The audio file may be corrupted.')
        setPlayingId(null)
        audioRef.current = null
      }

      // Store reference and play
      audioRef.current = audio
      setPlayingId(voiceId)
      await audio.play()
    } catch (err: any) {
      setError(err.message || 'Unable to play voice preview. Please try again.')
      setPlayingId(null)
      audioRef.current = null
    }
  }

  return (
    <div className="voice-library-overlay" role="dialog" aria-modal="true" aria-labelledby="voice-library-title">
      <div className="voice-library-modal">
        <div className="voice-library-header">
          <h2 id="voice-library-title">🎙️ Voice Library</h2>
          <button 
            className="close-button" 
            onClick={onClose}
            aria-label="Close voice library"
          >
            ✕
          </button>
        </div>

        {error && (
          <ErrorMessage 
            message={error} 
            onDismiss={() => setError(null)} 
          />
        )}

        <div className="voice-library-content">
          <div className="upload-section">
            <label htmlFor="voice-upload" className="visually-hidden">
              Upload voice sample audio file
            </label>
            <input
              id="voice-upload"
              ref={fileInputRef}
              type="file"
              accept="audio/*"
              onChange={handleUpload}
              style={{ display: 'none' }}
              disabled={uploading}
              aria-describedby="upload-hint"
            />
            <button
              className="upload-button"
              onClick={() => fileInputRef.current?.click()}
              disabled={uploading || loading}
              aria-label="Upload voice sample"
            >
              {uploading ? '⏳ Uploading...' : '📤 Upload Voice Sample'}
            </button>
            <p id="upload-hint" className="upload-hint">
              Upload a 10-30 second audio sample (max 10MB) in MP3, WAV, or other format
            </p>
          </div>

          <div className="voices-list" role="list" aria-label="Voice samples">
            {loading ? (
              <LoadingSpinner size="medium" text="Loading voice library..." />
            ) : voices.length === 0 ? (
              <div className="empty-state" role="status">
                <p>No voices yet. Upload your first voice sample!</p>
              </div>
            ) : (
              voices.map((voice) => (
                <div key={voice.id} className="voice-card" role="listitem">
                  <div className="voice-icon" aria-hidden="true">🗣️</div>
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
                      disabled={uploading}
                      aria-label={playingId === voice.id ? `Stop playing ${voice.name}` : `Play preview of ${voice.name}`}
                      aria-pressed={playingId === voice.id}
                    >
                      {playingId === voice.id ? '⏸️' : '▶️'}
                    </button>
                    <button
                      className="action-button delete"
                      onClick={() => handleDelete(voice.id)}
                      title="Delete voice"
                      disabled={uploading}
                      aria-label={`Delete ${voice.name}`}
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
