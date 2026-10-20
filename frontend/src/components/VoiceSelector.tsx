import { useState, useEffect, useCallback, memo } from 'react'
import './VoiceSelector.css'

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
  selectedVoiceId: string | null
  onSelect: (voiceId: string | null) => void
}

function VoiceSelector({ selectedVoiceId, onSelect }: Props) {
  const [voices, setVoices] = useState<Voice[]>([])
  const [loading, setLoading] = useState(false)
  const [isOpen, setIsOpen] = useState(false)

  const fetchVoices = useCallback(async () => {
    setLoading(true)
    
    try {
      const response = await fetch('/api/v1/voices/')
      if (!response.ok) throw new Error('Failed to fetch voices')
      
      const data = await response.json()
      setVoices(data)
    } catch (err) {
      // Silently fail - voices are optional
    } finally {
      setLoading(false)
    }
  }, [])

  const handleSelect = useCallback((voiceId: string | null) => {
    onSelect(voiceId)
    setIsOpen(false)
  }, [onSelect])

  useEffect(() => {
    if (isOpen) {
      fetchVoices()
    }
  }, [isOpen, fetchVoices])

  const selectedVoice = voices.find(v => v.id === selectedVoiceId)

  return (
    <div className="voice-selector">
      <button 
        className="voice-selector-button"
        onClick={() => setIsOpen(!isOpen)}
      >
        <span className="voice-icon">🎤</span>
        <span className="voice-label">
          {selectedVoice ? selectedVoice.name : 'Default Voice'}
        </span>
        <span className="dropdown-icon">{isOpen ? '▲' : '▼'}</span>
      </button>

      {isOpen && (
        <>
          <div 
            className="voice-selector-backdrop" 
            onClick={() => setIsOpen(false)}
          />
          <div className="voice-selector-dropdown">
            {loading ? (
              <div className="voice-loading">Loading voices...</div>
            ) : (
              <>
                <div 
                  className={`voice-option ${!selectedVoiceId ? 'selected' : ''}`}
                  onClick={() => handleSelect(null)}
                >
                  <div className="voice-option-icon">🤖</div>
                  <div className="voice-option-info">
                    <div className="voice-option-name">Default Voice</div>
                    <div className="voice-option-desc">System TTS voice</div>
                  </div>
                  {!selectedVoiceId && <span className="checkmark">✓</span>}
                </div>

                {voices.length === 0 ? (
                  <div className="voice-empty">
                    No custom voices uploaded yet.
                    <br />
                    <span className="voice-hint">
                      Upload voices in the Voice Library
                    </span>
                  </div>
                ) : (
                  voices.map((voice) => (
                    <div
                      key={voice.id}
                      className={`voice-option ${selectedVoiceId === voice.id ? 'selected' : ''}`}
                      onClick={() => handleSelect(voice.id)}
                    >
                      <div className="voice-option-icon">🗣️</div>
                      <div className="voice-option-info">
                        <div className="voice-option-name">{voice.name}</div>
                        {voice.description && (
                          <div className="voice-option-desc">{voice.description}</div>
                        )}
                        <div className="voice-option-meta">
                          {voice.language} {voice.gender && `• ${voice.gender}`}
                        </div>
                      </div>
                      {selectedVoiceId === voice.id && <span className="checkmark">✓</span>}
                    </div>
                  ))
                )}
              </>
            )}
          </div>
        </>
      )}
    </div>
  )
}

export default memo(VoiceSelector)
