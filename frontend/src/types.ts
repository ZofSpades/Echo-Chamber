export interface Personality {
  key: string
  name: string
  traits: string[]
  style: string
  background: string
  is_default?: boolean
}

export interface Conversation {
  id: string
  user_id: string
  title: string
  personality_name: string
  mode: string
  started_at: string
  ended_at: string | null
  message_count?: number
}

export interface Message {
  id: string
  conversation_id: string
  speaker_type: 'user' | 'ai'
  personality_name?: string
  text_content: string
  audio_path?: string
  emotion?: string
  confidence?: number
  timestamp: string
}

export interface WebSocketMessage {
  type: 'status' | 'transcription' | 'emotion' | 'response' | 'audio' | 'error' | 'control'
  data: any
}
