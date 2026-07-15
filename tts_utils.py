"""
TTS Integration for AI-Trailer using Edge-TTS
==============================================
Uses Edge-TTS for high-quality, free text-to-speech generation.
No API keys required, works offline after initial voice download.
"""

import sys
import asyncio
from pathlib import Path
from typing import Optional, Dict
import hashlib

# Add the TTS project to path (not needed - edge-tts is standalone)
# TTS_PROJECT_PATH = Path(r"C:\Users\Media\Desktop\AI v2\AAAZiz")
# sys.path.insert(0, str(TTS_PROJECT_PATH))

try:
    import edge_tts
except ImportError:
    print("Warning: edge-tts not installed. Install with: pip install edge-tts")
    edge_tts = None

import config


class TrailerTTS:
    """
    Text-to-Speech engine for trailer narration using Edge-TTS.
    Free, high-quality, no API keys required.
    """
    
    def __init__(self):
        self.voice_pools = {
            'en': {
                'Male': ['en-US-ChristopherNeural', 'en-US-EricNeural', 'en-US-GuyNeural'],
                'Female': ['en-US-JennyNeural', 'en-US-MichelleNeural', 'en-US-AriaNeural']
            },
            'ru': {
                'Male': ['ru-RU-DmitryNeural'],
                'Female': ['ru-RU-SvetlanaNeural']
            },
            'uz': {
                'Male': ['uz-UZ-SardorNeural'],
                'Female': ['uz-UZ-MadinaNeural']
            },
        }
        
        # Default voices for each language
        self.default_voices = {
            'en': 'en-US-ChristopherNeural',
            'ru': 'ru-RU-DmitryNeural',
            'uz': 'uz-UZ-SardorNeural',
        }
    
    def get_voice(self, lang: str, gender: str = "Male", voice_index: int = 0) -> str:
        """
        Get a voice for the specified language and gender.
        
        Args:
            lang: Language code ('en', 'ru', 'uz')
            gender: 'Male' or 'Female'
            voice_index: Index for voice variation (0, 1, 2...)
        
        Returns:
            Voice identifier string
        """
        lang_pool = self.voice_pools.get(lang)
        if not lang_pool:
            print(f"Warning: No voice pool for language '{lang}', using English default")
            return self.default_voices['en']
        
        gender_pool = lang_pool.get(gender, lang_pool.get('Male'))
        return gender_pool[voice_index % len(gender_pool)]
    
    async def generate_speech_async(
        self,
        text: str,
        output_path: str,
        lang: str = 'en',
        gender: str = 'Male',
        voice_index: int = 0,
        rate: str = '+0%',
        volume: str = '+0%'
    ) -> Optional[str]:
        """
        Generate speech from text asynchronously.
        
        Args:
            text: Text to convert to speech
            output_path: Path to save the audio file
            lang: Language code
            gender: Voice gender
            voice_index: Voice variation index
            rate: Speech rate (e.g., '+10%', '-10%')
            volume: Speech volume (e.g., '+10%', '-10%')
        
        Returns:
            Path to generated audio file, or None on error
        """
        if not edge_tts:
            print("Error: edge-tts not available")
            return None
        
        if not text or not text.strip():
            print("Error: Empty text provided")
            return None
        
        voice = self.get_voice(lang, gender, voice_index)
        
        try:
            # Create communicate object with voice and prosody
            communicate = edge_tts.Communicate(
                text,
                voice,
                rate=rate,
                volume=volume
            )
            
            # Save to file
            await communicate.save(output_path)
            
            print(f"✓ Generated TTS: {Path(output_path).name} ({len(text)} chars, {voice})")
            return output_path
            
        except Exception as e:
            print(f"Error generating TTS: {e}")
            return None
    
    def generate_speech(
        self,
        text: str,
        output_path: str,
        lang: str = 'en',
        gender: str = 'Male',
        voice_index: int = 0,
        rate: str = '+0%',
        volume: str = '+0%'
    ) -> Optional[str]:
        """
        Synchronous wrapper for generate_speech_async.
        """
        return asyncio.run(
            self.generate_speech_async(text, output_path, lang, gender, voice_index, rate, volume)
        )
    
    async def generate_narration_segments_async(
        self,
        segments: list[dict],
        output_dir: Path,
        lang: str = 'en',
        gender: str = 'Male'
    ) -> list[dict]:
        """
        Generate TTS for multiple narration segments.
        
        Args:
            segments: List of dicts with 'id', 'text', 'duration' keys
            output_dir: Directory to save audio files
            lang: Language code
            gender: Voice gender
        
        Returns:
            List of segments with added 'audio_path' key
        """
        output_dir = Path(output_dir)
        output_dir.mkdir(parents=True, exist_ok=True)
        
        results = []
        for i, segment in enumerate(segments):
            text = segment.get('text', '')
            segment_id = segment.get('id', f'segment_{i}')
            
            # Generate unique filename
            text_hash = hashlib.md5(text.encode()).hexdigest()[:8]
            output_path = output_dir / f"narration_{segment_id}_{text_hash}.mp3"
            
            # Generate speech
            audio_path = await self.generate_speech_async(
                text=text,
                output_path=str(output_path),
                lang=lang,
                gender=gender,
                voice_index=i  # Vary voice slightly for different segments
            )
            
            # Add audio path to segment
            segment_copy = segment.copy()
            segment_copy['audio_path'] = audio_path
            results.append(segment_copy)
        
        return results
    
    def generate_narration_segments(
        self,
        segments: list[dict],
        output_dir: Path,
        lang: str = 'en',
        gender: str = 'Male'
    ) -> list[dict]:
        """
        Synchronous wrapper for generate_narration_segments_async.
        """
        return asyncio.run(
            self.generate_narration_segments_async(segments, output_dir, lang, gender)
        )


def test_tts():
    """Test the TTS engine."""
    print("Testing TTS Engine...")
    
    tts = TrailerTTS()
    
    # Test English
    test_text = "Welcome to Dramo Club. Watch the best series with high quality dubbing."
    output_path = config.TTS_CACHE_DIR / "test_en.mp3"
    
    result = tts.generate_speech(
        text=test_text,
        output_path=str(output_path),
        lang='en',
        gender='Male'
    )
    
    if result:
        print(f"✓ TTS test successful: {result}")
        return True
    else:
        print("✗ TTS test failed")
        return False


if __name__ == "__main__":
    config.ensure_dirs()
    test_tts()
