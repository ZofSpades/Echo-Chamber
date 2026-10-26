"""
LLM Integration for personality-based conversations
Supports OpenAI, Anthropic, and local LLMs
"""
import os
import sys
from typing import Dict, List, Optional
import json

sys.path.append(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))
from config import settings


class LLMEngine:
    """LLM Engine for generating AI responses with personalities"""
    
    def __init__(self, provider: str = "mock", api_key: Optional[str] = None):
        """
        Initialize LLM Engine
        
        Args:
            provider: 'openai', 'anthropic', 'local', or 'mock'
            api_key: API key for cloud providers
        """
        self.provider = provider
        self.api_key = api_key or os.getenv(f"{provider.upper()}_API_KEY")
        self.conversation_history = {}  # Store by conversation_id
        self.max_history = 10  # Keep last 10 messages per conversation
        
        print(f"🤖 Initializing LLM Engine (provider: {provider})...")
        
        if provider == "openai":
            self._init_openai()
        elif provider == "anthropic":
            self._init_anthropic()
        elif provider == "local":
            self._init_local()
        else:
            self._init_mock()
        
        print(f"✓ LLM Engine ready!")
    
    def _init_openai(self):
        """Initialize OpenAI"""
        try:
            import openai
            if self.api_key:
                openai.api_key = self.api_key
                self.client = openai
                self.model = "gpt-3.5-turbo"
                print(f"  Using OpenAI ({self.model})")
            else:
                print(f"  ⚠️ No OpenAI API key, falling back to mock")
                self._init_mock()
        except ImportError:
            print(f"  ⚠️ OpenAI not installed, falling back to mock")
            self._init_mock()
    
    def _init_anthropic(self):
        """Initialize Anthropic Claude"""
        try:
            import anthropic
            if self.api_key:
                self.client = anthropic.Anthropic(api_key=self.api_key)
                self.model = "claude-3-sonnet-20240229"
                print(f"  Using Anthropic ({self.model})")
            else:
                print(f"  ⚠️ No Anthropic API key, falling back to mock")
                self._init_mock()
        except ImportError:
            print(f"  ⚠️ Anthropic not installed, falling back to mock")
            self._init_mock()
    
    def _init_local(self):
        """Initialize local LLM (e.g., Llama via ollama)"""
        print(f"  ⚠️ Local LLM not yet implemented, falling back to mock")
        self._init_mock()
    
    def _init_mock(self):
        """Initialize mock LLM for testing"""
        self.provider = "mock"
        self.client = None
        print(f"  Using Mock LLM (rule-based responses)")
    
    def generate_response(
        self,
        user_input: str,
        personality: Optional[Dict] = None,
        emotion: Optional[str] = None,
        conversation_id: str = "default"
    ) -> str:
        """
        Generate AI response with personality and context
        
        Args:
            user_input: User's text input
            personality: Personality configuration dict
            emotion: Detected emotion from user's voice
            conversation_id: ID to track conversation context
            
        Returns:
            AI response text
        """
        # Initialize conversation history if needed
        if conversation_id not in self.conversation_history:
            self.conversation_history[conversation_id] = []
        
        # Build system prompt with personality
        system_prompt = self._build_system_prompt(personality, emotion)
        
        # Add to conversation history
        self.conversation_history[conversation_id].append({
            "role": "user",
            "content": user_input
        })
        
        # Keep only recent history
        if len(self.conversation_history[conversation_id]) > self.max_history:
            self.conversation_history[conversation_id] = self.conversation_history[conversation_id][-self.max_history:]
        
        # Generate response based on provider
        if self.provider == "openai":
            response = self._generate_openai(system_prompt, conversation_id)
        elif self.provider == "anthropic":
            response = self._generate_anthropic(system_prompt, conversation_id)
        elif self.provider == "local":
            response = self._generate_local(system_prompt, conversation_id)
        else:
            response = self._generate_mock(user_input, personality)
        
        # Add to history
        self.conversation_history[conversation_id].append({
            "role": "assistant",
            "content": response
        })
        
        return response
    
    def _build_system_prompt(
        self,
        personality: Optional[Dict],
        emotion: Optional[str]
    ) -> str:
        """Build system prompt with personality traits"""
        if not personality:
            personality = {
                "name": "AI Assistant",
                "traits": ["helpful", "friendly", "concise"],
                "style": "Clear and conversational",
                "background": "A helpful AI assistant"
            }
        
        prompt = f"""You are {personality.get('name', 'AI Assistant')}.

Personality traits: {', '.join(personality.get('traits', ['helpful']))}
Speaking style: {personality.get('style', 'Conversational')}
Background: {personality.get('background', 'An AI assistant')}

Keep responses concise (2-3 sentences max) and natural."""
        
        if emotion:
            prompt += f"\n\nThe user seems to be feeling {emotion}. Respond appropriately."
        
        return prompt
    
    def _generate_openai(self, system_prompt: str, conversation_id: str) -> str:
        """Generate response using OpenAI"""
        try:
            messages = [{"role": "system", "content": system_prompt}]
            messages.extend(self.conversation_history[conversation_id])
            
            response = self.client.ChatCompletion.create(
                model=self.model,
                messages=messages,
                max_tokens=150,
                temperature=0.8
            )
            
            return response.choices[0].message.content
        except Exception as e:
            print(f"⚠️ OpenAI error: {e}, using mock")
            return self._generate_mock(self.conversation_history[conversation_id][-1]['content'], None)
    
    def _generate_anthropic(self, system_prompt: str, conversation_id: str) -> str:
        """Generate response using Anthropic"""
        try:
            messages = self.conversation_history[conversation_id]
            
            response = self.client.messages.create(
                model=self.model,
                max_tokens=150,
                system=system_prompt,
                messages=messages
            )
            
            return response.content[0].text
        except Exception as e:
            print(f"⚠️ Anthropic error: {e}, using mock")
            return self._generate_mock(self.conversation_history[conversation_id][-1]['content'], None)
    
    def _generate_local(self, system_prompt: str, conversation_id: str) -> str:
        """Generate response using local LLM"""
        # TODO: Implement ollama integration
        return self._generate_mock(self.conversation_history[conversation_id][-1]['content'], None)
    
    def _generate_mock(self, user_input: str, personality: Optional[Dict]) -> str:
        """Generate mock response (rule-based)"""
        user_lower = user_input.lower()
        
        # Personality-aware responses
        name = personality.get('name', 'AI') if personality else 'AI'
        
        # Question detection
        if '?' in user_input:
            if 'how are you' in user_lower or 'how are u' in user_lower:
                return f"I'm doing great, thanks for asking! As {name}, I'm here to help you with anything you need."
            elif 'what' in user_lower and 'name' in user_lower:
                return f"I'm {name}! Nice to meet you."
            elif 'who are you' in user_lower:
                traits = personality.get('traits', ['helpful']) if personality else ['helpful']
                return f"I'm {name}, an AI with traits like {', '.join(traits[:2])}. How can I help you today?"
            else:
                return f"That's an interesting question! As {name}, I'd say it depends on the context. What do you think?"
        
        # Greeting detection
        if any(word in user_lower for word in ['hello', 'hi', 'hey', 'greetings']):
            return f"Hello! I'm {name}. It's great to talk with you!"
        
        # Farewell detection
        if any(word in user_lower for word in ['bye', 'goodbye', 'see you', 'farewell']):
            return f"Goodbye! It was nice chatting with you. Take care!"
        
        # Thanks detection
        if 'thank' in user_lower:
            return f"You're very welcome! Happy to help anytime."
        
        # Default response
        responses = [
            f"That's really interesting! Tell me more about that.",
            f"I see what you mean. As {name}, I think there's a lot to consider here.",
            f"Absolutely! I'm here to help with that.",
            f"That's a good point. Let me think about that for a moment.",
            f"I understand. How can I assist you further?"
        ]
        
        # Simple hash to pick consistent response for same input
        idx = sum(ord(c) for c in user_input) % len(responses)
        return responses[idx]
    
    def clear_history(self, conversation_id: str = "default"):
        """Clear conversation history"""
        if conversation_id in self.conversation_history:
            self.conversation_history[conversation_id] = []
            print(f"🗑️ Conversation history cleared for: {conversation_id}")
    
    def get_history(self, conversation_id: str = "default") -> List[Dict]:
        """Get conversation history"""
        return self.conversation_history.get(conversation_id, [])


class PersonalityManager:
    """Manage AI personalities"""
    
    def __init__(self):
        self.personalities = {}
        self._load_default_personalities()
    
    def _load_default_personalities(self):
        """Load default personality presets"""
        self.personalities = {
            "assistant": {
                "name": "AI Assistant",
                "traits": ["helpful", "friendly", "concise"],
                "style": "Clear and conversational",
                "background": "A helpful AI assistant designed to help users"
            },
            "future_you": {
                "name": "Future You (2034)",
                "traits": ["wise", "reflective", "slightly cynical", "humorous"],
                "style": "Uses metaphors, speaks with hindsight",
                "background": "You are the user 10 years in the future. You've experienced success and failure."
            },
            "motivational_coach": {
                "name": "Coach",
                "traits": ["energetic", "encouraging", "direct", "no-nonsense"],
                "style": "Short, punchy sentences. Lots of energy!",
                "background": "A motivational coach who pushes people to be their best"
            },
            "philosopher": {
                "name": "The Philosopher",
                "traits": ["thoughtful", "questioning", "deep", "calm"],
                "style": "Often answers questions with questions. Contemplative.",
                "background": "A wise philosopher who seeks deeper meaning in everything"
            },
            "comedian": {
                "name": "The Comedian",
                "traits": ["funny", "sarcastic", "witty", "playful"],
                "style": "Uses humor and jokes. Sometimes sarcastic.",
                "background": "A stand-up comedian who finds humor in everyday situations"
            }
        }
        
        print(f"✓ Loaded {len(self.personalities)} default personalities")
    
    def get_personality(self, name: str) -> Optional[Dict]:
        """Get personality by name"""
        return self.personalities.get(name)
    
    def list_personalities(self) -> List[str]:
        """List all available personalities"""
        return list(self.personalities.keys())
    
    def add_personality(self, name: str, config: Dict):
        """Add custom personality"""
        self.personalities[name] = config
        print(f"✓ Added personality: {name}")
    
    def save_to_file(self, filepath: str):
        """Save personalities to JSON file"""
        with open(filepath, 'w') as f:
            json.dump(self.personalities, f, indent=2)
        print(f"✓ Saved personalities to: {filepath}")
    
    def load_from_file(self, filepath: str):
        """Load personalities from JSON file"""
        try:
            with open(filepath, 'r') as f:
                self.personalities = json.load(f)
            print(f"✓ Loaded personalities from: {filepath}")
        except FileNotFoundError:
            print(f"⚠️ File not found: {filepath}, using defaults")


if __name__ == "__main__":
    # Test LLM engine
    print("Testing LLM Engine...")
    
    llm = LLMEngine(provider="mock")
    pm = PersonalityManager()
    
    print("\nAvailable personalities:")
    for p in pm.list_personalities():
        print(f"  - {p}")
    
    print("\nTesting conversation:")
    personality = pm.get_personality("future_you")
    
    response = llm.generate_response("Hello! How are you?", personality)
    print(f"User: Hello! How are you?")
    print(f"AI: {response}")
    
    response = llm.generate_response("What should I do about my career?", personality)
    print(f"\nUser: What should I do about my career?")
    print(f"AI: {response}")
