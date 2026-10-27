import { useState, useEffect } from 'react'
import './App.css'
import Chat from './components/Chat'
import PersonalitySelector from './components/PersonalitySelector'
import VoiceLibrary from './components/VoiceLibrary'
import DebateArena from './components/DebateArena'
import LoadingSpinner from './components/LoadingSpinner'
import ErrorMessage from './components/ErrorMessage'
import { Personality, Conversation } from './types'

function App() {
  const [personalities, setPersonalities] = useState<Personality[]>([])
  const [selectedPersonality, setSelectedPersonality] = useState<string>('assistant')
  const [conversation, setConversation] = useState<Conversation | null>(null)
  const [loading, setLoading] = useState(false)
  const [loadingPersonalities, setLoadingPersonalities] = useState(true)
  const [error, setError] = useState<string | null>(null)
  const [showVoiceLibrary, setShowVoiceLibrary] = useState(false)
  const [showDebateArena, setShowDebateArena] = useState(false)

  // Fetch personalities on mount
  useEffect(() => {
    fetchPersonalities()
  }, [])

  const fetchPersonalities = async () => {
    setLoadingPersonalities(true)
    setError(null)
    try {
      const response = await fetch('/api/v1/personalities')
      if (!response.ok) {
        throw new Error('Unable to load AI personalities. Please refresh the page.')
      }
      const data = await response.json()
      setPersonalities(data)
    } catch (err: any) {
      setError(err.message || 'Unable to connect to server. Please check your connection.')
    } finally {
      setLoadingPersonalities(false)
    }
  }

  const startConversation = async () => {
    setLoading(true)
    setError(null)
    
    try {
      const response = await fetch('/api/v1/conversations/', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({
          title: `Chat with ${personalities.find(p => p.key === selectedPersonality)?.name || 'AI'}`,
          personality_name: selectedPersonality,
          mode: 'single'
        })
      })
      
      if (!response.ok) {
        const errorData = await response.json().catch(() => ({}))
        throw new Error(errorData.detail || 'Unable to start conversation. Please try again.')
      }
      
      const data = await response.json()
      setConversation(data)
    } catch (err: any) {
      setError(err.message || 'Unable to start conversation. Please check your connection.')
    } finally {
      setLoading(false)
    }
  }

  const endConversation = () => {
    setConversation(null)
  }

  return (
    <div className="app">
      <header className="app-header">
        <div className="header-content">
          <div>
            <h1>🎙️ Echo Chamber</h1>
            <p>Where AI Personalities Come to Life</p>
          </div>
          <div className="header-buttons">
            <button 
              className="header-button debate"
              onClick={() => setShowDebateArena(true)}
              aria-label="Open debate arena"
            >
              🎭 Debate Arena
            </button>
            <button 
              className="header-button voice-library"
              onClick={() => setShowVoiceLibrary(true)}
              aria-label="Open voice library"
            >
              🗣️ Voice Library
            </button>
          </div>
        </div>
      </header>

      {error && (
        <ErrorMessage 
          message={error} 
          onDismiss={() => setError(null)}
          type="error"
        />
      )}

      <main className="app-main" role="main">
        {loadingPersonalities ? (
          <LoadingSpinner size="large" text="Loading personalities..." fullscreen={false} />
        ) : !conversation ? (
          <div className="setup-container">
            <div className="setup-card">
              <h2 id="setup-heading">Choose Your AI Personality</h2>
              <PersonalitySelector
                personalities={personalities}
                selected={selectedPersonality}
                onSelect={setSelectedPersonality}
                onUpdate={fetchPersonalities}
              />
              <button
                className="start-button"
                onClick={startConversation}
                disabled={loading || personalities.length === 0}
                aria-label="Start conversation with selected personality"
                aria-describedby="setup-heading"
              >
                {loading ? '⏳ Starting...' : 'Start Conversation'}
              </button>
            </div>
          </div>
        ) : (
          <Chat
            conversation={conversation}
            personality={personalities.find(p => p.key === selectedPersonality)}
            onEnd={endConversation}
          />
        )}
      </main>

      <footer className="app-footer" role="contentinfo">
        <p>Built with ❤️ and ML | Phase 4: Polish & Optimization</p>
      </footer>

      {showVoiceLibrary && (
        <VoiceLibrary onClose={() => setShowVoiceLibrary(false)} />
      )}

      {showDebateArena && (
        <DebateArena 
          onClose={() => setShowDebateArena(false)} 
        />
      )}
    </div>
  )
}

export default App
