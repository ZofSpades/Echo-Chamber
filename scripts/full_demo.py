"""
Full Echo Chamber Demo - Complete conversation loop
ASR → LLM → TTS with personality support
"""
import sys
import os

sys.path.append(os.path.join(os.path.dirname(__file__), '..', 'backend'))

from app.core.asr import ASREngine
from app.core.tts import TTSEngine
from app.core.llm import LLMEngine, PersonalityManager
from app.core.audio_processor import AudioProcessor
import sounddevice as sd
import soundfile as sf
import time


class EchoChamber:
    """Complete Echo Chamber conversation system"""
    
    def __init__(self, personality_name: str = "assistant"):
        """Initialize Echo Chamber with all components"""
        print("=" * 60)
        print("🎙️  ECHO CHAMBER - Full Demo")
        print("=" * 60)
        print("\n📦 Initializing components...\n")
        
        # Initialize components
        self.audio_processor = AudioProcessor()
        print("✓ Audio Processor ready\n")
        
        print("⏳ Loading ASR (Whisper)...")
        self.asr = ASREngine(model_size="base")
        print()
        
        print("⏳ Loading TTS...")
        self.tts = TTSEngine()
        print()
        
        print("⏳ Loading LLM...")
        self.llm = LLMEngine(provider="mock")
        print()
        
        print("⏳ Loading personalities...")
        self.pm = PersonalityManager()
        self.personality_name = personality_name
        self.personality = self.pm.get_personality(personality_name)
        print()
        
        print("=" * 60)
        print("✅ All systems ready!")
        print(f"🎭 Active personality: {self.personality['name']}")
        print("=" * 60)
    
    def record_audio(self, duration: int = 5, sample_rate: int = 16000) -> str:
        """Record audio from microphone"""
        print(f"\n🎤 Recording for {duration} seconds...")
        print("💬 Speak now!")
        
        try:
            audio = sd.rec(
                int(duration * sample_rate),
                samplerate=sample_rate,
                channels=1,
                dtype='float32'
            )
            sd.wait()
            
            # Save to temp file
            output_path = "../data/audio/recordings/user_input.wav"
            os.makedirs(os.path.dirname(output_path), exist_ok=True)
            sf.write(output_path, audio, sample_rate)
            
            print(f"✓ Audio saved")
            return output_path
            
        except Exception as e:
            print(f"❌ Recording failed: {e}")
            print("⚠️ Make sure your microphone is accessible")
            return None
    
    def play_audio(self, file_path: str):
        """Play audio file"""
        try:
            print(f"\n🔊 Playing AI response...")
            audio, sr = sf.read(file_path)
            sd.play(audio, sr)
            sd.wait()
            print("✓ Playback complete")
        except Exception as e:
            print(f"❌ Playback failed: {e}")
    
    def process_text_input(self, text: str):
        """Process text input (no recording)"""
        print(f"\n💬 You: {text}")
        
        # Generate AI response
        print("🤖 AI thinking...")
        response = self.llm.generate_response(
            text,
            personality=self.personality
        )
        
        print(f"💬 {self.personality['name']}: {response}")
        
        # Synthesize speech
        output_path = f"../data/audio/generated/response_{int(time.time())}.mp3"
        print("\n🔊 Synthesizing speech...")
        success = self.tts.synthesize(response, output_path)
        
        if success:
            self.play_audio(output_path)
        
        return response
    
    def process_voice_input(self, audio_path: str):
        """Process voice input (full pipeline)"""
        # Transcribe
        print("\n🔄 Transcribing...")
        result = self.asr.transcribe(audio_path)
        
        if not result['success']:
            print(f"❌ Transcription failed: {result.get('error')}")
            return None
        
        user_text = result['text']
        print(f"💬 You said: '{user_text}'")
        
        # Generate response
        print("🤖 AI thinking...")
        response = self.llm.generate_response(
            user_text,
            personality=self.personality
        )
        
        print(f"💬 {self.personality['name']}: {response}")
        
        # Synthesize
        output_path = f"../data/audio/generated/response_{int(time.time())}.mp3"
        print("\n🔊 Synthesizing speech...")
        success = self.tts.synthesize(response, output_path)
        
        if success:
            self.play_audio(output_path)
        
        return response
    
    def change_personality(self, name: str):
        """Change active personality"""
        new_personality = self.pm.get_personality(name)
        if new_personality:
            self.personality = new_personality
            self.personality_name = name
            self.llm.clear_history()
            print(f"\n🎭 Switched to: {self.personality['name']}")
        else:
            print(f"\n❌ Personality '{name}' not found")
    
    def list_personalities(self):
        """List available personalities"""
        print("\n🎭 Available personalities:")
        for name in self.pm.list_personalities():
            p = self.pm.get_personality(name)
            current = "👉 " if name == self.personality_name else "   "
            print(f"{current}{name}: {p['name']}")
            print(f"     Traits: {', '.join(p['traits'])}")
    
    def run_interactive(self):
        """Run interactive conversation loop"""
        print("\n" + "=" * 60)
        print("🎙️ Interactive Mode")
        print("=" * 60)
        print("\nCommands:")
        print("  1. Voice input (record from mic)")
        print("  2. Text input (type message)")
        print("  3. Change personality")
        print("  4. List personalities")
        print("  5. Clear history")
        print("  6. Exit")
        print("=" * 60)
        
        while True:
            try:
                print("\n" + "-" * 60)
                choice = input("Choose option (1-6): ").strip()
                
                if choice == "1":
                    # Voice input
                    duration = int(input("Recording duration (seconds, default 5): ") or "5")
                    audio_path = self.record_audio(duration)
                    if audio_path:
                        self.process_voice_input(audio_path)
                
                elif choice == "2":
                    # Text input
                    text = input("\n💬 Your message: ").strip()
                    if text:
                        self.process_text_input(text)
                
                elif choice == "3":
                    # Change personality
                    self.list_personalities()
                    name = input("\nEnter personality name: ").strip()
                    self.change_personality(name)
                
                elif choice == "4":
                    # List personalities
                    self.list_personalities()
                
                elif choice == "5":
                    # Clear history
                    self.llm.clear_history()
                    print("\n🗑️ Conversation history cleared")
                
                elif choice == "6":
                    # Exit
                    print("\n👋 Goodbye!")
                    break
                
                else:
                    print("\n❌ Invalid choice")
                    
            except KeyboardInterrupt:
                print("\n\n👋 Interrupted. Goodbye!")
                break
            except Exception as e:
                print(f"\n❌ Error: {e}")


def main():
    """Main entry point"""
    print("\n🎉 Welcome to Echo Chamber!")
    print("This demo shows the complete conversation pipeline:\n")
    print("  Voice/Text → ASR → LLM → TTS → Audio\n")
    
    # Choose personality
    pm = PersonalityManager()
    print("Available personalities:")
    for i, name in enumerate(pm.list_personalities(), 1):
        p = pm.get_personality(name)
        print(f"  {i}. {name}: {p['name']}")
    
    choice = input("\nSelect personality (1-5, default 1): ").strip() or "1"
    personality_names = pm.list_personalities()
    
    try:
        idx = int(choice) - 1
        personality_name = personality_names[idx]
    except:
        personality_name = "assistant"
    
    # Initialize Echo Chamber
    chamber = EchoChamber(personality_name=personality_name)
    
    # Run interactive mode
    chamber.run_interactive()


if __name__ == "__main__":
    try:
        main()
    except KeyboardInterrupt:
        print("\n\n👋 Interrupted. Goodbye!")
    except Exception as e:
        print(f"\n❌ Error: {e}")
        import traceback
        traceback.print_exc()
