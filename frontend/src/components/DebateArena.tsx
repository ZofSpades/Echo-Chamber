import { useState, useRef } from 'react'
import { Personality } from '../types'
import './DebateArena.css'

interface Props {
  personalities: Personality[]
  onClose: () => void
}

interface DebateMessage {
  speaker: string
  text: string
  timestamp: Date
}

function DebateArena({ personalities, onClose }: Props) {
  const [selectedPersonalities, setSelectedPersonalities] = useState<string[]>([])
  const [topic, setTopic] = useState('')
  const [numTurns, setNumTurns] = useState(3)
  const [messages, setMessages] = useState<DebateMessage[]>([])
  const [isDebating, setIsDebating] = useState(false)
  const [error, setError] = useState<string | null>(null)
  const messagesEndRef = useRef<HTMLDivElement>(null)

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
      // Call debate API
      const response = await fetch('/api/v1/debate', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({
          personalities: selectedPersonalities,
          topic: topic,
          num_turns: numTurns
        })
      })

      if (!response.ok) {
        throw new Error('Debate failed to start')
      }

      const data = await response.json()
      
      // Display messages in order
      const debateMessages: DebateMessage[] = data.messages.map((msg: any) => ({
        speaker: msg.personality,
        text: msg.text,
        timestamp: new Date()
      }))

      setMessages(debateMessages)

    } catch (err) {
      console.error('Debate error:', err)
      setError('Failed to start debate. The backend debate endpoint may not be available yet.')
      
      // For now, show mock debate
      showMockDebate()
    } finally {
      setIsDebating(false)
    }
  }

  const showMockDebate = () => {
    // Mock debate for demonstration
    const mockMessages: DebateMessage[] = []
    const speakers = selectedPersonalities.map(key => 
      personalities.find(p => p.key === key)?.name || key
    )

    for (let turn = 0; turn < numTurns; turn++) {
      speakers.forEach((speaker, idx) => {
        mockMessages.push({
          speaker: speaker,
          text: `Turn ${turn + 1}: This is ${speaker}'s perspective on "${topic}". Each personality would provide their unique viewpoint based on their traits and style.`,
          timestamp: new Date()
        })
      })
    }

    // Simulate streaming
    let index = 0
    const interval = setInterval(() => {
      if (index < mockMessages.length) {
        setMessages(prev => [...prev, mockMessages[index]])
        index++
        messagesEndRef.current?.scrollIntoView({ behavior: 'smooth' })
      } else {
        clearInterval(interval)
      }
    }, 1000)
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
    <div className="debate-arena-overlay">
      <div className="debate-arena-modal">
        <div className="debate-arena-header">
          <h2>🎭 Debate Arena</h2>
          <button className="close-button" onClick={onClose}>✕</button>
        </div>

        {error && (
          <div className="error-message">
            {error}
            <button onClick={() => setError(null)}>✕</button>
          </div>
        )}

        {messages.length === 0 ? (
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
              <h3>Number of Turns</h3>
              <div className="turns-selector">
                {[1, 2, 3, 4, 5].map((n) => (
                  <button
                    key={n}
                    className={`turn-button ${numTurns === n ? 'selected' : ''}`}
                    onClick={() => setNumTurns(n)}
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
              <p>{selectedPersonalities.length} participants • {numTurns} turns each</p>
            </div>

            <div className="messages-container">
              {messages.map((msg, idx) => {
                const personality = personalities.find(p => p.name === msg.speaker)
                return (
                  <div key={idx} className="debate-message">
                    <div
                      className="speaker-avatar"
                      style={{ background: getPersonalityColor(personality?.key || '') }}
                    >
                      {msg.speaker.charAt(0)}
                    </div>
                    <div className="message-content">
                      <div className="message-header">
                        <span className="speaker-name">{msg.speaker}</span>
                        <span className="message-time">
                          {msg.timestamp.toLocaleTimeString()}
                        </span>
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
