import { useState, useRef, useEffect } from 'react'
import LoadingSpinner from './LoadingSpinner'
import ErrorMessage from './ErrorMessage'
import './DebateArena.css'

interface Personality {
  key: string
  name: string
  description: string
  traits: string[]
}

interface Props {
  onClose: () => void
}

interface DebateMessage {
  round: number
  speaker: string
  personality_key: string
  text: string
  timestamp: number
}

function DebateArena({ onClose }: Props) {
  const [personalities, setPersonalities] = useState<Personality[]>([])
  const [loading, setLoading] = useState(true)
  const [selectedPersonalities, setSelectedPersonalities] = useState<string[]>([])
  const [topic, setTopic] = useState('')
  const [rounds, setRounds] = useState(3)
  const [messages, setMessages] = useState<DebateMessage[]>([])
  const [isDebating, setIsDebating] = useState(false)
  const [error, setError] = useState<string | null>(null)
  const messagesEndRef = useRef<HTMLDivElement>(null)

  useEffect(() => {
    fetchPersonalities()
  }, [])

  const fetchPersonalities = async () => {
    try {
      const response = await fetch('/api/v1/debates/personalities')
      if (!response.ok) {
        throw new Error('Unable to load personalities. Please try again.')
      }
      
      const data = await response.json()
      setPersonalities(data)
    } catch (err: any) {
      setError(err.message || 'Unable to connect to server. Please check your connection.')
    } finally {
      setLoading(false)
    }
  }

  const togglePersonality = (key: string) => {
    if (selectedPersonalities.includes(key)) {
      setSelectedPersonalities(selectedPersonalities.filter(k => k !== key))
    } else if (selectedPersonalities.length < 5) {
      setSelectedPersonalities([...selectedPersonalities, key])
    }
  }

  const startDebate = async () => {
    if (selectedPersonalities.length < 2) {
      setError('Please select at least 2 personalities')
      return
    }

    if (!topic.trim()) {
      setError('Please enter a debate topic')
      return
    }

    setIsDebating(true)
    setError(null)
    setMessages([])

    try {
      // Call real debate API
      const response = await fetch('/api/v1/debates/create', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({
          topic: topic.trim(),
          personality_names: selectedPersonalities,
          rounds: rounds
        })
      })

      if (!response.ok) {
        const errorData = await response.json().catch(() => ({}))
        throw new Error(errorData.detail || 'Unable to start debate. Please try again.')
      }

      const data = await response.json()
      
      // Set messages from real debate transcript
      setMessages(data.transcript)

      // Scroll to bottom
      setTimeout(() => {
        messagesEndRef.current?.scrollIntoView({ behavior: 'smooth' })
      }, 100)

    } catch (err: any) {
      setError(err.message || 'Unable to start debate. Please try again.')
    } finally {
      setIsDebating(false)
    }
  }

  const getPersonalityColor = (key: string) => {
    const colors: Record<string, string> = {
      assistant: '#667eea',
      future_you: '#764ba2',
      motivational_coach: '#f093fb',
      philosopher: '#4facfe',
      comedian: '#43e97b'
    }
    return colors[key] || '#667eea'
  }

  return (
    <div className="debate-arena-overlay" role="dialog" aria-modal="true" aria-labelledby="debate-arena-title">
      <div className="debate-arena-modal">
        <div className="debate-arena-header">
          <h2 id="debate-arena-title">🎭 Debate Arena</h2>
          <button 
            className="close-button" 
            onClick={onClose}
            aria-label="Close debate arena"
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

        {loading ? (
          <LoadingSpinner size="medium" text="Loading personalities..." />
        ) : messages.length === 0 ? (
          <div className="debate-setup">
            <div className="setup-section">
              <h3>Select Participants (2-5)</h3>
              <div className="personality-grid">
                {personalities.map((personality) => (
                  <div
                    key={personality.key}
                    className={`personality-chip ${
                      selectedPersonalities.includes(personality.key) ? 'selected' : ''
                    }`}
                    onClick={() => togglePersonality(personality.key)}
                    style={{
                      borderColor: selectedPersonalities.includes(personality.key)
                        ? getPersonalityColor(personality.key)
                        : 'rgba(255,255,255,0.1)'
                    }}
                  >
                    <span className="personality-name">{personality.name}</span>
                    {selectedPersonalities.includes(personality.key) && (
                      <span className="checkmark">✓</span>
                    )}
                  </div>
                ))}
              </div>
              <p className="selection-count">
                {selectedPersonalities.length} of 5 selected
              </p>
            </div>

            <div className="setup-section">
              <h3>Debate Topic</h3>
              <input
                type="text"
                className="topic-input"
                placeholder="e.g., Is AI going to replace humans?"
                value={topic}
                onChange={(e) => setTopic(e.target.value)}
                disabled={isDebating}
              />
            </div>

            <div className="setup-section">
              <h3>Number of Rounds</h3>
              <div className="turns-selector">
                {[1, 2, 3, 4, 5].map((n) => (
                  <button
                    key={n}
                    className={`turn-button ${rounds === n ? 'selected' : ''}`}
                    onClick={() => setRounds(n)}
                    disabled={isDebating}
                  >
                    {n}
                  </button>
                ))}
              </div>
            </div>

            <button
              className="start-debate-button"
              onClick={startDebate}
              disabled={isDebating || selectedPersonalities.length < 2 || !topic.trim()}
            >
              {isDebating ? '⏳ Starting Debate...' : '🎭 Start Debate'}
            </button>
          </div>
        ) : (
          <div className="debate-messages">
            <div className="debate-topic-banner">
              <h3>Topic: {topic}</h3>
              <p>{selectedPersonalities.length} participants • {rounds} rounds each</p>
            </div>

            <div className="messages-container">
              {messages.map((msg, idx) => {
                return (
                  <div key={idx} className="debate-message">
                    <div
                      className="speaker-avatar"
                      style={{ background: getPersonalityColor(msg.personality_key) }}
                    >
                      {msg.speaker.charAt(0)}
                    </div>
                    <div className="message-content">
                      <div className="message-header">
                        <span className="speaker-name">{msg.speaker}</span>
                        <span className="message-round">Round {msg.round}</span>
                      </div>
                      <div className="message-text">{msg.text}</div>
                    </div>
                  </div>
                )
              })}
              <div ref={messagesEndRef} />
            </div>

            <button className="new-debate-button" onClick={() => setMessages([])}>
              🔄 New Debate
            </button>
          </div>
        )}
      </div>
    </div>
  )
}

export default DebateArena
