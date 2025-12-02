"""
ASR (Automatic Speech Recognition) module
Supports both local Whisper and Gladia API
"""
import httpx
from pathlib import Path
from typing import List, Dict, Optional
import json
from faster_whisper import WhisperModel
from config import GLADIA_API_KEY


class ASRResult:
    """ASR result with word-level timestamps"""
    
    def __init__(self, text: str, words: List[Dict]):
        """
        Initialize ASR result
        
        Args:
            text: Full transcription text
            words: List of word dictionaries with 'word', 'start', 'end'
        """
        self.text = text
        self.words = words  # [{"word": "hello", "start": 0.0, "end": 0.5}, ...]


class LocalWhisperASR:
    """Local Whisper ASR using faster-whisper"""
    
    def __init__(self, model_size: str = "base"):
        """
        Initialize Whisper model
        
        Args:
            model_size: Model size ('tiny', 'base', 'small', 'medium', 'large')
        """
        print(f"Loading Whisper {model_size} model...")
        self.model = WhisperModel(model_size, device="cpu", compute_type="int8")
        print("✓ Whisper model loaded")
    
    def transcribe(self, audio_path: Path, language: str = "en") -> ASRResult:
        """
        Transcribe audio file
        
        Args:
            audio_path: Path to audio file
            language: Language code (default: 'en')
        
        Returns:
            ASRResult with transcription and word timestamps
        """
        segments, info = self.model.transcribe(
            str(audio_path),
            language=language,
            word_timestamps=True,
            vad_filter=True  # Voice Activity Detection
        )
        
        full_text = []
        all_words = []
        
        for segment in segments:
            full_text.append(segment.text)
            
            # Extract word-level timestamps
            if hasattr(segment, 'words') and segment.words:
                for word in segment.words:
                    all_words.append({
                        "word": word.word.strip(),
                        "start": word.start,
                        "end": word.end
                    })
        
        return ASRResult(
            text=" ".join(full_text).strip(),
            words=all_words
        )


class GladiaASR:
    """Gladia API ASR (cloud-based)"""
    
    def __init__(self, api_key: Optional[str] = None):
        """
        Initialize Gladia ASR
        
        Args:
            api_key: Gladia API key (defaults to environment variable)
        """
        self.api_key = api_key or GLADIA_API_KEY
        if not self.api_key:
            raise ValueError("Gladia API key is required")
        
        self.base_url = "https://api.gladia.io/v2/transcription"
    
    async def transcribe(self, audio_path: Path, language: str = "en") -> ASRResult:
        """
        Transcribe audio file using Gladia API
        
        Args:
            audio_path: Path to audio file
            language: Language code
        
        Returns:
            ASRResult with transcription and word timestamps
        """
        async with httpx.AsyncClient(timeout=300.0) as client:
            # Upload audio
            with open(audio_path, 'rb') as f:
                files = {'audio': f}
                headers = {'x-gladia-key': self.api_key}
                
                response = await client.post(
                    self.base_url,
                    headers=headers,
                    files=files,
                    data={
                        'language': language,
                        'output_format': 'json',
                        'enable_word_timestamps': True
                    }
                )
                response.raise_for_status()
                result = response.json()
        
        # Parse Gladia response (adjust based on actual API response format)
        full_text = result.get('transcription', {}).get('full_transcript', '')
        
        # Extract word-level timestamps
        words = []
        for utterance in result.get('transcription', {}).get('utterances', []):
            for word_obj in utterance.get('words', []):
                words.append({
                    'word': word_obj.get('word', ''),
                    'start': word_obj.get('start', 0.0),
                    'end': word_obj.get('end', 0.0)
                })
        
        return ASRResult(text=full_text, words=words)


# Singleton instances
_local_whisper: Optional[LocalWhisperASR] = None
_gladia_asr: Optional[GladiaASR] = None


def get_asr_engine(use_gladia: bool = False) -> LocalWhisperASR:
    """
    Get ASR engine instance (local Whisper by default)
    
    Args:
        use_gladia: Whether to use Gladia API (requires API key)
    
    Returns:
        ASR engine instance
    """
    global _local_whisper, _gladia_asr
    
    if use_gladia:
        if _gladia_asr is None:
            _gladia_asr = GladiaASR()
        return _gladia_asr
    else:
        if _local_whisper is None:
            _local_whisper = LocalWhisperASR(model_size="base")
        return _local_whisper
