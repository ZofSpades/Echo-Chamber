"""
Multi-AI Debate System
Allows multiple AI personalities to debate a topic
"""
import os
import sys
from typing import List, Dict
import time

sys.path.append(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))

from app.core.llm import LLMEngine, PersonalityManager
from app.core.tts import TTSEngine


class DebateManager:
    """Manage debates between multiple AI personalities"""
    
    def __init__(self):
        """Initialize debate manager"""
        self.personality_manager = PersonalityManager()
        self.debate_history = []
    
    def create_debate(
        self,
        topic: str,
        personality_names: List[str],
        rounds: int = 3
    ) -> List[Dict]:
        """
        Create a debate between multiple personalities
        
        Args:
            topic: Debate topic
            personality_names: List of personality names to debate
            rounds: Number of debate rounds
            
        Returns:
            List of debate exchanges
        """
        print("=" * 60)
        print("🤼 MULTI-AI DEBATE")
        print("=" * 60)
        print(f"\n📋 Topic: {topic}")
        print(f"🎭 Participants:")
        
        # Initialize personalities
        debaters = []
        for name in personality_names:
            personality = self.personality_manager.get_personality(name)
            if personality:
                llm = LLMEngine(provider="mock")
                debaters.append({
                    'name': name,
                    'personality': personality,
                    'llm': llm
                })
                print(f"   - {personality['name']}")
            else:
                print(f"   ⚠️  Personality '{name}' not found, skipping")
        
        if len(debaters) < 2:
            print("\n❌ Need at least 2 debaters!")
            return []
        
        print(f"\n🔄 Rounds: {rounds}")
        print("=" * 60)
        
        # Run debate
        debate_transcript = []
        
        for round_num in range(rounds):
            print(f"\n{'='*60}")
            print(f"Round {round_num + 1}/{rounds}")
            print(f"{'='*60}")
            
            for debater in debaters:
                # Build context from previous statements
                context = self._build_debate_context(
                    topic,
                    debate_transcript,
                    debater['name']
                )
                
                # Generate response
                response = debater['llm'].generate_response(
                    context,
                    debater['personality']
                )
                
                # Add to transcript
                entry = {
                    'round': round_num + 1,
                    'speaker': debater['personality']['name'],
                    'personality_key': debater['name'],
                    'text': response,
                    'timestamp': time.time()
                }
                debate_transcript.append(entry)
                
                # Print
                print(f"\n🎭 {debater['personality']['name']}:")
                print(f"   {response}")
                
                time.sleep(0.3)  # Pause between speakers
        
        print("\n" + "=" * 60)
        print("🎉 Debate complete!")
        print("=" * 60)
        
        self.debate_history.append({
            'topic': topic,
            'participants': [d['personality']['name'] for d in debaters],
            'rounds': rounds,
            'transcript': debate_transcript,
            'timestamp': time.time()
        })
        
        return debate_transcript
    
    def _build_debate_context(
        self,
        topic: str,
        transcript: List[Dict],
        current_speaker: str
    ) -> str:
        """Build context for debate response"""
        
        # For first round, just use topic
        if not transcript:
            return f"The debate topic is: '{topic}'. Please give your opening statement."
        
        # Build context from previous statements
        context = f"Debate topic: '{topic}'.\n\n"
        context += "Previous statements:\n"
        
        # Last 3 statements
        recent = transcript[-3:]
        for entry in recent:
            if entry['personality_key'] != current_speaker:
                context += f"- {entry['speaker']}: {entry['text']}\n"
        
        context += f"\nNow give your response or rebuttal."
        
        return context
    
    def save_transcript(self, filepath: str, debate_index: int = -1):
        """Save debate transcript to file"""
        if not self.debate_history:
            print("❌ No debates to save")
            return
        
        debate = self.debate_history[debate_index]
        
        with open(filepath, 'w', encoding='utf-8') as f:
            f.write(f"DEBATE TRANSCRIPT\n")
            f.write(f"=" * 60 + "\n\n")
            f.write(f"Topic: {debate['topic']}\n")
            f.write(f"Participants: {', '.join(debate['participants'])}\n")
            f.write(f"Rounds: {debate['rounds']}\n")
            f.write(f"\n" + "=" * 60 + "\n\n")
            
            for entry in debate['transcript']:
                f.write(f"[Round {entry['round']}] {entry['speaker']}:\n")
                f.write(f"{entry['text']}\n\n")
            
            f.write("=" * 60 + "\n")
            f.write("END OF TRANSCRIPT\n")
        
        print(f"✓ Transcript saved: {filepath}")


class AudioDebateManager(DebateManager):
    """Debate manager with audio synthesis"""
    
    def __init__(self):
        """Initialize audio debate manager"""
        super().__init__()
        self.tts = TTSEngine()
    
    def create_audio_debate(
        self,
        topic: str,
        personality_names: List[str],
        rounds: int = 3,
        output_dir: str = "../data/audio/debates"
    ) -> List[Dict]:
        """
        Create debate with audio synthesis
        
        Args:
            topic: Debate topic
            personality_names: List of personality names
            rounds: Number of rounds
            output_dir: Directory to save audio files
            
        Returns:
            Debate transcript with audio paths
        """
        # Create debate
        transcript = self.create_debate(topic, personality_names, rounds)
        
        if not transcript:
            return []
        
        # Create output directory
        os.makedirs(output_dir, exist_ok=True)
        debate_id = int(time.time())
        
        print(f"\n🔊 Generating audio for debate...")
        
        # Synthesize each statement
        for i, entry in enumerate(transcript):
            audio_path = os.path.join(
                output_dir,
                f"debate_{debate_id}_round{entry['round']}_speaker{i}.mp3"
            )
            
            success = self.tts.synthesize(entry['text'], audio_path)
            
            if success:
                entry['audio_path'] = audio_path
                print(f"✓ Generated audio {i+1}/{len(transcript)}")
        
        print(f"✓ All audio generated!")
        
        return transcript


if __name__ == "__main__":
    # Test debate
    print("Testing Multi-AI Debate System...")
    
    debate_manager = DebateManager()
    
    # Create debate
    transcript = debate_manager.create_debate(
        topic="Should we build more AI or focus on regulating existing AI?",
        personality_names=["philosopher", "motivational_coach", "comedian"],
        rounds=2
    )
    
    # Save transcript
    if transcript:
        debate_manager.save_transcript("../data/debates/test_debate.txt")
