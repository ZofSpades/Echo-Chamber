import { useState, useEffect, useRef } from 'react'
import { Conversation, Personality, Message, WebSocketMessage } from '../types'
import { useAudioRecorder } from '../hooks/useAudioRecorder'
import AudioWaveform from './AudioWaveform'
import VoiceSelector from './VoiceSelector'
import ErrorMessage from './ErrorMessage'
import './Chat.css'

interface Props {
  conversation: Conversation
  personality?: Personality
  onEnd: () => void
}

function Chat({ conversation, personality, onEnd }: Props) {
  const [messages, setMessages] = useState<Message[]>([])
  const [inputText, setInputText] = useState('')
  const [isConnected, setIsConnected] = useState(false)
  const [isProcessing, setIsProcessing] = useState(false)
  const [status, setStatus] = useState('')
  const [error, setError] = useState<string | null>(null)
  const [selectedVoiceId, setSelectedVoiceId] = useState<string | null>(null)
  
  const wsRef = useRef<WebSocket | null>(null)
  const messagesEndRef = useRef<HTMLDivElement>(null)
  const audioRef = useRef<HTMLAudioElement>(null)
  
  // Audio recording hook
  const {
    isRecording,
    audioBlob,
    startRecording,
    stopRecording,
    clearRecording,
    error: recordingError
  } = useAudioRecorder()

  useEffect(() => {
    // Connect to WebSocket
    const protocol = window.location.protocol === 'https:' ? 'wss:' : 'ws:'
    const wsUrl = `${protocol}//${window.location.host}/ws/conversation/${conversation.id}`
    
    const ws = new WebSocket(wsUrl)
    wsRef.current = ws

    ws.onopen = () => {
      setIsConnected(true)
      setError(null)
    }

    ws.onmessage = (event) => {
      const wsMessage: WebSocketMessage = JSON.parse(event.data)
      handleWebSocketMessage(wsMessage)
    }

    ws.onerror = () => {
      setError('Connection lost. Please check your network and refresh the page.')
      setIsConnected(false)
    }

    ws.onclose = () => {
      setIsConnected(false)
      setStatus('Disconnected')
    }

    // Cleanup on unmount
    return () => {
      if (ws.readyState === WebSocket.OPEN) {
        ws.send(JSON.stringify({
          type: 'control',
          data: { action: 'close' }
        }))
      }
      ws.close()
    }
  }, [conversation.id])

  useEffect(() => {
    // Scroll to bottom when messages change
    messagesEndRef.current?.scrollIntoView({ behavior: 'smooth' })
  }, [messages])

  // Handle recorded audio
  useEffect(() => {
    if (audioBlob && isConnected && !isProcessing) {
      sendAudioMessage(audioBlob)
      clearRecording()
    }
  }, [audioBlob, isConnected, isProcessing])

  // Show recording error
  useEffect(() => {
    if (recordingError) {
      setError(recordingError)
    }
  }, [recordingError])

  const handleWebSocketMessage = (wsMessage: WebSocketMessage) => {
    switch (wsMessage.type) {
      case 'status':
        setStatus(wsMessage.data.message)
        if (wsMessage.data.message.includes('Connected')) {
          setIsProcessing(false)
        }
        break
        
      case 'transcription':
        // Add user message from transcription
        const userMsg: Message = {
          id: Date.now().toString(),
          conversation_id: conversation.id,
          speaker_type: 'user',
          text_content: wsMessage.data.text,
          timestamp: new Date().toISOString()
        }
        setMessages(prev => [...prev, userMsg])
        break
        
      case 'emotion':
        setStatus(`Detected emotion: ${wsMessage.data.emotion} (${(wsMessage.data.confidence * 100).toFixed(0)}%)`)
        break
        
      case 'response':
        // Add AI message
        const aiMsg: Message = {
          id: Date.now().toString(),
          conversation_id: conversation.id,
          speaker_type: 'ai',
          personality_name: wsMessage.data.personality,
          text_content: wsMessage.data.text,
          timestamp: new Date().toISOString()
        }
        setMessages(prev => [...prev, aiMsg])
        setIsProcessing(false)
        setStatus('')
        break
        
      case 'audio':
        // Play audio
        playAudio(wsMessage.data.audio_base64)
        break
        
      case 'error':
        setError(wsMessage.data.message)
        setIsProcessing(false)
        setStatus('')
        break
    }
  }

  const playAudio = (base64Audio: string) => {
    try {
      const audioBlob = base64ToBlob(base64Audio, 'audio/mp3')
      const audioUrl = URL.createObjectURL(audioBlob)
      
      if (audioRef.current) {
        audioRef.current.src = audioUrl
        audioRef.current.play().catch(() => {
          setError('Unable to play audio. Please check your audio settings.')
        })
      }
    } catch (err) {
      setError('Unable to play audio response. Please try again.')
    }
  }

  const base64ToBlob = (base64: string, contentType: string) => {
    const byteCharacters = atob(base64)
    const byteNumbers = new Array(byteCharacters.length)
    
    for (let i = 0; i < byteCharacters.length; i++) {
      byteNumbers[i] = byteCharacters.charCodeAt(i)
    }
    
    const byteArray = new Uint8Array(byteNumbers)
    return new Blob([byteArray], { type: contentType })
  }

  const sendMessage = () => {
    if (!inputText.trim() || !isConnected || isProcessing) return

    // Add user message immediately
    const userMsg: Message = {
      id: Date.now().toString(),
      conversation_id: conversation.id,
      speaker_type: 'user',
      text_content: inputText,
      timestamp: new Date().toISOString()
    }
    setMessages(prev => [...prev, userMsg])

    // Send via WebSocket with optional voice_id
    wsRef.current?.send(JSON.stringify({
      type: 'text',
      data: inputText,
      voice_id: selectedVoiceId
    }))

    setInputText('')
    setIsProcessing(true)
    setStatus('Processing...')
  }

  const sendAudioMessage = async (blob: Blob) => {
    if (!isConnected || isProcessing) return

    try {
      setIsProcessing(true)
      setStatus('Converting audio...')

      // Convert blob to base64
      const base64Audio = await blobToBase64(blob)

      // Send via WebSocket with optional voice_id
      wsRef.current?.send(JSON.stringify({
        type: 'audio',
        data: base64Audio,
        voice_id: selectedVoiceId
      }))

      setStatus('Transcribing...')
    } catch (err: any) {
      setError('Unable to send audio message. Please try again.')
      setIsProcessing(false)
    }
  }

  const blobToBase64 = (blob: Blob): Promise<string> => {
    return new Promise((resolve, reject) => {
      const reader = new FileReader()
      reader.onloadend = () => {
        const base64 = reader.result as string
        // Remove data URL prefix
        const base64Data = base64.split(',')[1]
        resolve(base64Data)
      }
      reader.onerror = reject
      reader.readAsDataURL(blob)
    })
  }

  const handleKeyPress = (e: React.KeyboardEvent) => {
    if (e.key === 'Enter' && !e.shiftKey) {
      e.preventDefault()
      sendMessage()
    }
  }

  return (
    <div className="chat-container" role="main" aria-label="Chat conversation">
      <div className="chat-header">
        <div className="chat-info">
          <h2 id="chat-title">
            {personality?.name || 'AI Assistant'}
            {!isConnected && <span className="status-badge disconnected" role="status" aria-live="polite">Disconnected</span>}
            {isConnected && <span className="status-badge connected" role="status" aria-live="polite">Connected</span>}
          </h2>
          <p>{personality?.background}</p>
        </div>
        <div className="chat-header-controls">
          <VoiceSelector 
            selectedVoiceId={selectedVoiceId}
            onSelect={setSelectedVoiceId}
          />
          <button 
            className="end-button" 
            onClick={onEnd}
            aria-label="End chat conversation"
          >
            End Chat
          </button>
        </div>
      </div>

      {error && (
        <ErrorMessage 
          message={error} 
          onDismiss={() => setError(null)} 
        />
      )}

      <div 
        className="messages-container" 
        role="log" 
        aria-live="polite" 
        aria-label="Chat messages"
        aria-labelledby="chat-title"
      >
        {messages.length === 0 && (
          <div className="empty-state" role="status">
            <p>👋 Say hello to start the conversation!</p>
          </div>
        )}
        
        {messages.map((message) => (
          <div
            key={message.id}
            className={`message ${message.speaker_type}`}
          >
            <div className="message-avatar">
              {message.speaker_type === 'user' ? '👤' : '🤖'}
            </div>
            <div className="message-content">
              <div className="message-header">
                <span className="message-sender">
                  {message.speaker_type === 'user' ? 'You' : personality?.name}
                </span>
                <span className="message-time">
                  {new Date(message.timestamp).toLocaleTimeString()}
                </span>
              </div>
              <div className="message-text">{message.text_content}</div>
              {message.emotion && (
                <div className="message-emotion">
                  Emotion: {message.emotion} ({message.confidence}%)
                </div>
              )}
            </div>
          </div>
        ))}
        
        {isProcessing && (
          <div className="message ai processing" role="status" aria-live="polite" aria-label="AI is thinking">
            <div className="message-avatar" aria-hidden="true">🤖</div>
            <div className="message-content">
              <div className="typing-indicator" aria-label="Typing indicator">
                <span></span>
                <span></span>
                <span></span>
              </div>
              {status && <div className="status-text">{status}</div>}
            </div>
          </div>
        )}
        
        <div ref={messagesEndRef} />
      </div>

      <div className="chat-input-container" role="form" aria-label="Message input form">
        <label htmlFor="chat-input" className="visually-hidden">Type your message</label>
        <textarea
          id="chat-input"
          className="chat-input"
          placeholder={isRecording ? "Recording..." : "Type your message..."}
          value={inputText}
          onChange={(e) => setInputText(e.target.value)}
          onKeyPress={handleKeyPress}
          disabled={!isConnected || isProcessing || isRecording}
          rows={1}
          aria-label="Message input"
          aria-describedby="chat-input-hint"
        />
        <span id="chat-input-hint" className="visually-hidden">
          Press Enter to send, Shift+Enter for new line
        </span>
        <button
          className={`mic-button ${isRecording ? 'recording' : ''}`}
          onClick={isRecording ? stopRecording : startRecording}
          disabled={!isConnected || isProcessing}
          title={isRecording ? "Stop recording" : "Start recording"}
          aria-label={isRecording ? "Stop voice recording" : "Start voice recording"}
          aria-pressed={isRecording}
        >
          {isRecording ? '⏹️' : '🎤'}
        </button>
        <button
          className="send-button"
          onClick={sendMessage}
          disabled={!inputText.trim() || !isConnected || isProcessing || isRecording}
          aria-label="Send message"
        >
          Send
        </button>
      </div>

      <audio ref={audioRef} style={{ display: 'none' }} />
      
      <AudioWaveform isRecording={isRecording} />
    </div>
  )
}

export default Chat
