import { useState, useEffect, useRef } from 'react'
import { Conversation, Personality, Message, WebSocketMessage } from '../types'
import { useAudioRecorder } from '../hooks/useAudioRecorder'
import AudioWaveform from './AudioWaveform'
import VoiceSelector from './VoiceSelector'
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
    
    console.log('Connecting to WebSocket:', wsUrl)
    const ws = new WebSocket(wsUrl)
    wsRef.current = ws

    ws.onopen = () => {
      console.log('WebSocket connected')
      setIsConnected(true)
      setError(null)
    }

    ws.onmessage = (event) => {
      const wsMessage: WebSocketMessage = JSON.parse(event.data)
      console.log('WebSocket message:', wsMessage)
      
      handleWebSocketMessage(wsMessage)
    }

    ws.onerror = (error) => {
      console.error('WebSocket error:', error)
      setError('Connection error. Please try again.')
      setIsConnected(false)
    }

    ws.onclose = () => {
      console.log('WebSocket closed')
      setIsConnected(false)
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
        audioRef.current.play()
      }
    } catch (err) {
      console.error('Failed to play audio:', err)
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
    } catch (err) {
      console.error('Failed to send audio:', err)
      setError('Failed to send audio message')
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
    <div className="chat-container">
      <div className="chat-header">
        <div className="chat-info">
          <h2>
            {personality?.name || 'AI Assistant'}
            {!isConnected && <span className="status-badge disconnected">Disconnected</span>}
            {isConnected && <span className="status-badge connected">Connected</span>}
          </h2>
          <p>{personality?.background}</p>
        </div>
        <div className="chat-header-controls">
          <VoiceSelector 
            selectedVoiceId={selectedVoiceId}
            onSelect={setSelectedVoiceId}
          />
          <button className="end-button" onClick={onEnd}>End Chat</button>
        </div>
      </div>

      {error && (
        <div className="chat-error">
          {error}
          <button onClick={() => setError(null)}>✕</button>
        </div>
      )}

      <div className="messages-container">
        {messages.length === 0 && (
          <div className="empty-state">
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
          <div className="message ai processing">
            <div className="message-avatar">🤖</div>
            <div className="message-content">
              <div className="typing-indicator">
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

      <div className="chat-input-container">
        <textarea
          className="chat-input"
          placeholder={isRecording ? "Recording..." : "Type your message..."}
          value={inputText}
          onChange={(e) => setInputText(e.target.value)}
          onKeyPress={handleKeyPress}
          disabled={!isConnected || isProcessing || isRecording}
          rows={1}
        />
        <button
          className={`mic-button ${isRecording ? 'recording' : ''}`}
          onClick={isRecording ? stopRecording : startRecording}
          disabled={!isConnected || isProcessing}
          title={isRecording ? "Stop recording" : "Start recording"}
        >
          {isRecording ? '⏹️' : '🎤'}
        </button>
        <button
          className="send-button"
          onClick={sendMessage}
          disabled={!inputText.trim() || !isConnected || isProcessing || isRecording}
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
