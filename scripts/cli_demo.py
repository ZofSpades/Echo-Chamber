"""
Simple CLI demo for Echo Chamber
Test ASR + TTS pipeline
"""
import sys
import os

# Add backend to path
sys.path.append(os.path.join(os.path.dirname(__file__), '..', 'backend'))

from app.core.asr import ASREngine
from app.core.tts import TTSEngine
from app.core.audio_processor import AudioProcessor
import sounddevice as sd
import soundfile as sf
import numpy as np


def record_audio(duration: int = 5, sample_rate: int = 16000) -> str:
    """
    Record audio from microphone
    
    Args:
        duration: Recording duration in seconds
        sample_rate: Sample rate
        
    Returns:
        Path to saved audio file
    """
    print(f"\n🎤 Recording for {duration} seconds...")
    print("Speak now!")
    
    # Record audio
    audio = sd.rec(
        int(duration * sample_rate),
        samplerate=sample_rate,
        channels=1,
        dtype='float32'
    )
    sd.wait()
    
    # Save to file
    output_path = "../data/audio/recordings/temp_recording.wav"
    os.makedirs(os.path.dirname(output_path), exist_ok=True)
    sf.write(output_path, audio, sample_rate)
    
    print(f"✓ Audio saved: {output_path}")
    return output_path


def play_audio(file_path: str):
    """Play audio file"""
    print(f"\n🔊 Playing audio...")
    
    audio, sr = sf.read(file_path)
    sd.play(audio, sr)
    sd.wait()
    
    print("✓ Playback complete")


def main():
    """Main CLI demo"""
    print("=" * 60)
    print("🎙️  ECHO CHAMBER - CLI Demo")
    print("=" * 60)
    
    # Initialize components
    print("\n📦 Initializing components...")
    
    try:
        audio_processor = AudioProcessor()
        print("✓ Audio Processor ready")
        
        print("\n⏳ Loading Whisper ASR (this may take a minute)...")
        asr = ASREngine(model_size="base")  # Use 'base' for speed
        
        print("\n⏳ Loading TTS (this may take a minute)...")
        tts = TTSEngine()
        
    except Exception as e:
        print(f"\n❌ Error initializing: {e}")
        print("\nMake sure you have installed all dependencies:")
        print("  pip install -r requirements.txt")
        return
    
    print("\n" + "=" * 60)
    print("✓ All systems ready!")
    print("=" * 60)
    
    # Main loop
    while True:
        print("\n" + "-" * 60)
        print("Choose an option:")
        print("  1. Record and transcribe")
        print("  2. Text-to-speech")
        print("  3. Full conversation (record → transcribe → respond → speak)")
        print("  4. Exit")
        print("-" * 60)
        
        choice = input("\nEnter choice (1-4): ").strip()
        
        if choice == "1":
            # Record and transcribe
            duration = int(input("Recording duration (seconds, default 5): ") or "5")
            audio_path = record_audio(duration)
            
            print("\n🔄 Processing audio...")
            processed_audio, sr = audio_processor.process(audio_path)
            
            print("\n🎤 Transcribing...")
            result = asr.transcribe(audio_path)
            
            if result['success']:
                print(f"\n📝 Transcription: '{result['text']}'")
                print(f"   Language: {result['language']}")
            else:
                print(f"\n❌ Transcription failed: {result.get('error', 'Unknown error')}")
        
        elif choice == "2":
            # Text to speech
            text = input("\nEnter text to synthesize: ").strip()
            
            if text:
                output_path = "../data/audio/generated/tts_output.wav"
                
                print("\n🔊 Synthesizing speech...")
                success = tts.synthesize(text, output_path)
                
                if success:
                    play_audio(output_path)
                else:
                    print("❌ TTS failed")
        
        elif choice == "3":
            # Full conversation
            print("\n🎙️  Full conversation mode")
            duration = int(input("Recording duration (seconds, default 5): ") or "5")
            
            # Record
            audio_path = record_audio(duration)
            
            # Process
            print("\n🔄 Processing audio...")
            processed_audio, sr = audio_processor.process(audio_path)
            
            # Transcribe
            print("🎤 Transcribing...")
            result = asr.transcribe(audio_path)
            
            if not result['success']:
                print(f"❌ Transcription failed")
                continue
            
            user_text = result['text']
            print(f"\n📝 You said: '{user_text}'")
            
            # Simple response (later we'll add LLM)
            response = f"You said: {user_text}. This is a test response."
            print(f"🤖 AI response: '{response}'")
            
            # Synthesize response
            output_path = "../data/audio/generated/response.wav"
            print("\n🔊 Synthesizing response...")
            success = tts.synthesize(response, output_path)
            
            if success:
                play_audio(output_path)
        
        elif choice == "4":
            print("\n👋 Goodbye!")
            break
        
        else:
            print("\n❌ Invalid choice")


if __name__ == "__main__":
    try:
        main()
    except KeyboardInterrupt:
        print("\n\n👋 Interrupted. Goodbye!")
    except Exception as e:
        print(f"\n❌ Error: {e}")
        import traceback
        traceback.print_exc()
