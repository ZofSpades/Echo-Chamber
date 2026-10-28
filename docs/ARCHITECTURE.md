# Architecture Overview

Technical architecture and implementation details of Echo Chamber.

## Table of Contents
- [System Architecture](#system-architecture)
- [Technology Stack](#technology-stack)
- [Backend Architecture](#backend-architecture)
- [Frontend Architecture](#frontend-architecture)
- [Data Flow](#data-flow)
- [API Design](#api-design)
- [Extension Points](#extension-points)

## System Architecture

### High-Level Overview

```
┌─────────────────────────────────────────────────────────┐
│                     Frontend (React)                     │
│  ┌────────────┐  ┌────────────┐  ┌──────────────────┐  │
│  │ Personality│  │    Chat    │  │  Voice Cloning   │  │
│  │  Selector  │  │ Interface  │  │    Interface     │  │
│  └──────┬─────┘  └──────┬─────┘  └────────┬─────────┘  │
│         │                │                  │            │
│         └────────────────┴──────────────────┘            │
│                          │                               │
│                     HTTP + WebSocket                     │
│                          │                               │
└──────────────────────────┼───────────────────────────────┘
                           │
┌──────────────────────────┼───────────────────────────────┐
│                     Backend (FastAPI)                    │
│  ┌────────────────────────┴─────────────────────────┐   │
│  │              REST API + WebSocket                 │   │
│  └────────────┬─────────────────────┬─────────────┬──┘   │
│               │                     │             │      │
│  ┌────────────▼─────┐  ┌───────────▼──────┐  ┌───▼────┐ │
│  │   Conversation    │  │   AI Provider    │  │  TTS   │ │
│  │    Management     │  │     (LLM)        │  │ Engine │ │
│  └───────────────────┘  └──────────────────┘  └────────┘ │
│                                 │                  │      │
└─────────────────────────────────┼──────────────────┼──────┘
                                  │                  │
                    ┌─────────────┴────────┐  ┌──────▼──────┐
                    │  External AI APIs    │  │ Voice APIs  │
                    │  - OpenAI            │  │ - ElevenLabs│
                    │  - Anthropic         │  │ - Coqui TTS │
                    └──────────────────────┘  └─────────────┘
```

### Component Responsibilities

**Frontend:**
- User interface and interactions
- State management (React hooks)
- WebSocket connection handling
- Audio playback
- File upload for voice cloning

**Backend:**
- REST API endpoints
- WebSocket server for real-time chat
- LLM integration and prompt engineering
- Text-to-speech generation
- Voice cloning management
- Conversation state management

**External Services:**
- **AI Providers:** Generate intelligent responses
- **Voice Providers:** Convert text to speech
- **Voice Cloning:** Custom voice generation

## Technology Stack

### Frontend

| Technology | Version | Purpose |
|-----------|---------|---------|
| **React** | 18.2+ | UI framework |
| **TypeScript** | 5.0+ | Type safety |
| **Vite** | 4.3+ | Build tool & dev server |
| **Axios** | 1.4+ | HTTP client |
| **CSS3** | - | Styling (glassmorphism) |

**Why These Choices:**
- **React:** Component-based, large ecosystem, excellent for real-time UIs
- **TypeScript:** Catches errors early, better IDE support
- **Vite:** Fast dev server, optimized builds, hot module replacement
- **No heavy frameworks:** Keeps bundle small, maintains control

### Backend

| Technology | Version | Purpose |
|-----------|---------|---------|
| **FastAPI** | 0.104+ | Web framework |
| **Python** | 3.9+ | Language |
| **Uvicorn** | 0.24+ | ASGI server |
| **Pydantic** | 2.0+ | Data validation |
| **OpenAI** | 1.6+ | GPT integration |
| **Anthropic** | 0.8+ | Claude integration |

**Why These Choices:**
- **FastAPI:** Async support, automatic API docs, type hints
- **Python:** Best AI/ML ecosystem, easy integration with AI APIs
- **Uvicorn:** Fast ASGI server with WebSocket support
- **Pydantic:** Robust data validation and serialization

### Infrastructure

- **WebSocket:** Real-time bidirectional communication
- **REST API:** Standard CRUD operations
- **Environment Variables:** Configuration management
- **Modular Design:** Easy to extend and maintain

## Backend Architecture

### Project Structure

```
backend/
├── app/
│   ├── main.py                 # FastAPI application
│   ├── api/
│   │   ├── routes/
│   │   │   ├── conversations.py  # Conversation CRUD
│   │   │   ├── voices.py         # Voice management
│   │   │   └── health.py         # Health checks
│   │   └── websocket.py          # WebSocket handler
│   ├── core/
│   │   ├── config.py            # Configuration
│   │   ├── llm.py               # LLM integration
│   │   └── tts.py               # Text-to-speech
│   └── models/
│       ├── conversation.py      # Data models
│       └── message.py
├── requirements.txt             # Dependencies
└── .env                        # Environment config
```

### Core Modules

#### 1. LLM Module (`app/core/llm.py`)

**Responsibilities:**
- Manage AI provider connections
- Format prompts for each personality
- Handle conversation context
- Error handling and fallbacks

**Key Classes:**
```python
class LLMProvider:
    async def generate_response(
        message: str,
        personality: str,
        conversation_id: str
    ) -> str
```

**Personality Prompts:**
Each personality has a system prompt that shapes responses:
- **Philosopher:** Deep, thoughtful, asks probing questions
- **Devil's Advocate:** Challenges assumptions, plays counterpoint
- **Optimist:** Positive, finds opportunities, encouraging
- **Realist:** Practical, balanced, evidence-based
- **Creative:** Imaginative, unconventional, artistic

**Context Management:**
- Maintains conversation history per conversation_id
- Trims context when approaching token limits
- Preserves personality consistency

#### 2. TTS Module (`app/core/tts.py`)

**Responsibilities:**
- Text-to-speech generation
- Voice provider abstraction
- Voice cloning support
- Audio format conversion

**Key Classes:**
```python
class TTSEngine:
    async def generate_speech(text: str, voice: str) -> bytes
    async def clone_voice(audio_file: bytes) -> str
```

**Voice Providers:**
1. **Mock:** Returns silent audio for development
2. **ElevenLabs:** High-quality cloud TTS
3. **Coqui TTS:** Local, open-source, supports voice cloning

#### 3. WebSocket Handler (`app/api/websocket.py`)

**Responsibilities:**
- Manage WebSocket connections
- Handle real-time messaging
- Stream AI responses
- Error recovery

**Message Flow:**
```
Client → WebSocket → LLM → TTS → WebSocket → Client
```

**Message Types:**
```typescript
// Client → Server
{
  "message": "user message",
  "personality": "philosopher",
  "conversation_id": "uuid"
}

// Server → Client (text)
{
  "type": "message",
  "content": "AI response",
  "personality": "philosopher"
}

// Server → Client (audio)
{
  "type": "audio",
  "audio": "base64_encoded_audio"
}
```

### API Endpoints

#### Conversations

```
GET    /api/conversations          # List all conversations
POST   /api/conversations          # Create new conversation
GET    /api/conversations/{id}     # Get conversation details
DELETE /api/conversations/{id}     # Delete conversation
```

#### Messages

```
GET    /api/conversations/{id}/messages  # Get conversation messages
POST   /api/conversations/{id}/messages  # Add message (non-WebSocket)
```

#### Voices

```
GET    /api/voices                # List available voices
POST   /api/voices/clone          # Clone voice from audio
GET    /api/voices/{id}           # Get voice details
DELETE /api/voices/{id}           # Delete cloned voice
```

#### WebSocket

```
WS     /ws/{conversation_id}      # Real-time chat connection
```

#### Health

```
GET    /api/health                # System health check
```

## Frontend Architecture

### Project Structure

```
frontend/
├── src/
│   ├── App.tsx                   # Main component
│   ├── App.css                   # Main styles
│   ├── components/
│   │   ├── PersonalitySelector.tsx  # Personality selection
│   │   ├── PersonalitySelector.css
│   │   ├── Chat.tsx                 # Chat interface
│   │   └── Chat.css
│   ├── types/
│   │   └── index.ts                 # TypeScript types
│   └── index.css                    # Global styles
├── public/                          # Static assets
├── package.json
└── vite.config.ts
```

### Component Hierarchy

```
App
├── PersonalitySelector
│   └── PersonalityCard (x5)
└── Chat
    ├── MessageList
    │   ├── UserMessage
    │   └── AIMessage (with audio player)
    └── MessageInput
```

### State Management

Using React hooks for state:

```typescript
// Global state
const [conversationId, setConversationId] = useState<string>('');
const [selectedPersonality, setSelectedPersonality] = useState<string>('');

// Chat state
const [messages, setMessages] = useState<Message[]>([]);
const [input, setInput] = useState('');
const [isLoading, setIsLoading] = useState(false);

// WebSocket state
const [ws, setWs] = useState<WebSocket | null>(null);
```

### WebSocket Client

```typescript
const connectWebSocket = (conversationId: string) => {
  const ws = new WebSocket(
    `ws://localhost:8000/ws/${conversationId}`
  );

  ws.onmessage = (event) => {
    const data = JSON.parse(event.data);
    
    if (data.type === 'message') {
      // Add AI message to chat
      addMessage(data.content, 'ai');
    } else if (data.type === 'audio') {
      // Play audio response
      playAudio(data.audio);
    }
  };

  return ws;
};
```

## Data Flow

### Starting a Conversation

```
1. User clicks "Start Conversation" on personality
   ↓
2. Frontend: POST /api/conversations
   ↓
3. Backend: Create conversation record
   ↓
4. Backend: Return conversation_id
   ↓
5. Frontend: Connect WebSocket to /ws/{conversation_id}
   ↓
6. Frontend: Show chat interface
```

### Sending a Message

```
1. User types message and presses Enter
   ↓
2. Frontend: Send via WebSocket
   {
     "message": "...",
     "personality": "...",
     "conversation_id": "..."
   }
   ↓
3. Backend: Receive via WebSocket
   ↓
4. Backend: Call LLM API with context
   ↓
5. Backend: Generate text response
   ↓
6. Backend: Send text via WebSocket
   ↓
7. Frontend: Display AI message
   ↓
8. Backend: Generate TTS audio
   ↓
9. Backend: Send audio via WebSocket
   ↓
10. Frontend: Play audio response
```

### Voice Cloning Flow

```
1. User uploads audio file
   ↓
2. Frontend: POST /api/voices/clone (multipart/form-data)
   ↓
3. Backend: Receive audio file
   ↓
4. Backend: Process with Coqui TTS
   ↓
5. Backend: Save voice model
   ↓
6. Backend: Return voice_id
   ↓
7. Frontend: Store voice_id
   ↓
8. User selects cloned voice for responses
```

## API Design

### Design Principles

1. **RESTful:** Standard HTTP methods and status codes
2. **Type-Safe:** Pydantic models validate all data
3. **Async:** Non-blocking operations throughout
4. **Error Handling:** Consistent error responses
5. **Documentation:** Auto-generated OpenAPI docs

### Request/Response Format

**Success Response:**
```json
{
  "id": "uuid",
  "created_at": "2024-01-01T00:00:00Z",
  "data": { ... }
}
```

**Error Response:**
```json
{
  "error": "Error message",
  "detail": "Detailed explanation",
  "status_code": 400
}
```

### Authentication

Currently no authentication (single-user application).

**To add authentication:**
1. Add JWT token generation
2. Protect WebSocket with token query parameter
3. Add user model and database

## Extension Points

### Adding New AI Providers

1. Create provider class in `app/core/llm.py`:
```python
class NewProviderClient:
    async def generate(self, prompt: str) -> str:
        # Implementation
        pass
```

2. Add to `LLMProvider.generate_response()`:
```python
elif self.provider == "new_provider":
    response = await self.new_client.generate(prompt)
```

3. Add environment variable:
```env
NEW_PROVIDER_API_KEY=...
```

### Adding New Personalities

1. Add personality definition in `app/core/llm.py`:
```python
PERSONALITIES = {
    "new_personality": {
        "name": "New Personality",
        "system_prompt": "You are...",
        "color": "#hex"
    }
}
```

2. Add to frontend `PersonalitySelector.tsx`:
```typescript
const personalities = [
  // ...existing
  {
    id: 'new_personality',
    name: 'New Personality',
    icon: '🎭',
    color: '#hex',
    description: '...'
  }
];
```

3. Add CSS gradient in `PersonalitySelector.css`.

### Adding New Voice Providers

1. Create provider class in `app/core/tts.py`:
```python
class NewVoiceProvider:
    async def synthesize(self, text: str) -> bytes:
        # Implementation
        pass
```

2. Add to `TTSEngine.generate_speech()`:
```python
elif self.engine == "new_provider":
    audio = await self.new_provider.synthesize(text)
```

### Adding Database

Currently stores conversations in memory. To add persistence:

1. Install SQLAlchemy:
```bash
pip install sqlalchemy asyncpg
```

2. Create models:
```python
# app/models/database.py
from sqlalchemy import Column, String, DateTime
from sqlalchemy.ext.declarative import declarative_base

Base = declarative_base()

class Conversation(Base):
    __tablename__ = "conversations"
    id = Column(String, primary_key=True)
    personality = Column(String)
    created_at = Column(DateTime)
```

3. Replace in-memory storage with database queries.

### Adding Authentication

1. Install dependencies:
```bash
pip install python-jose passlib bcrypt
```

2. Create auth router:
```python
# app/api/routes/auth.py
@router.post("/login")
async def login(credentials: LoginRequest):
    # Verify credentials
    # Generate JWT token
    return {"token": token}
```

3. Protect routes with dependency:
```python
from fastapi import Depends
from app.core.auth import get_current_user

@router.get("/conversations")
async def get_conversations(user=Depends(get_current_user)):
    # Only authenticated users
    pass
```

## Performance Considerations

### Backend

- **Async Everything:** All I/O operations are async
- **Connection Pooling:** Reuse HTTP connections to AI APIs
- **Caching:** Cache AI responses for identical inputs (optional)
- **Rate Limiting:** Prevent API abuse

### Frontend

- **Code Splitting:** Lazy load components
- **Memoization:** Use React.memo for expensive renders
- **Virtual Scrolling:** For long message lists
- **Debouncing:** Debounce input for real-time features

### Network

- **WebSocket:** Persistent connection reduces overhead
- **Compression:** gzip for HTTP responses
- **CDN:** Serve static assets from CDN

## Security Considerations

### API Keys
- Never expose in frontend
- Use environment variables
- Rotate regularly

### CORS
- Restrict origins in production
- Never use `*` in production

### Input Validation
- Validate all user inputs
- Sanitize file uploads
- Limit message length

### Rate Limiting
- Prevent abuse of expensive AI APIs
- Implement per-user rate limits

### WebSocket
- Implement connection timeouts
- Validate all messages
- Handle malicious payloads

---

This architecture provides a solid foundation for real-time AI conversations with voice synthesis, while remaining extensible for future features like authentication, persistence, and additional AI providers.
