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
    """Gladia API ASR (cloud-based) using v2.1 API"""
    
    def __init__(self, api_key: Optional[str] = None):
        """
        Initialize Gladia ASR
        
        Args:
            api_key: Gladia API key (defaults to environment variable)
        """
        self.api_key = api_key or GLADIA_API_KEY
        if not self.api_key:
            raise ValueError("Gladia API key is required. Set GLADIA_API_KEY in .env file")
        
        self.upload_url = "https://api.gladia.io/v2/upload"
        self.transcription_url = "https://api.gladia.io/v2/transcription"
    
    def transcribe(self, audio_path: Path, language: str = "en") -> ASRResult:
        """
        Transcribe audio file using Gladia API v2.1 (sync version)
        
        Args:
            audio_path: Path to audio file
            language: Language code (e.g., 'en', 'es', 'fr')
        
        Returns:
            ASRResult with transcription and word timestamps
        """
        print(f"→ Using Gladia ASR API...")
        
        try:
            # Step 1: Upload audio file
            print(f"  → Uploading audio to Gladia...")
            with open(audio_path, 'rb') as f:
                upload_response = httpx.post(
                    self.upload_url,
                    headers={'x-gladia-key': self.api_key},
                    files={'audio': f},
                    timeout=120.0
                )
                upload_response.raise_for_status()
                audio_url = upload_response.json().get('audio_url')
            
            if not audio_url:
                raise ValueError("Failed to upload audio to Gladia")
            
            print(f"  ✓ Audio uploaded")
            
            # Step 2: Request transcription
            print(f"  → Requesting transcription...")
            transcription_data = {
                'audio_url': audio_url,
                'diarization': False,  # We use SpeechBrain for diarization
            }
            
            # Add language if specified
            if language and language != 'auto':
                transcription_data['language'] = language
            
            transcription_response = httpx.post(
                self.transcription_url,
                headers={
                    'x-gladia-key': self.api_key,
                    'Content-Type': 'application/json'
                },
                json=transcription_data,
                timeout=300.0
            )
            transcription_response.raise_for_status()
            post_result = transcription_response.json()
            
            # Step 3: Poll for results (Gladia v2 is async)
            result_url = post_result.get('result_url')
            if not result_url:
                raise ValueError(f"No result_url in Gladia response: {post_result}")
            
            print(f"  → Polling for transcription results...")
            max_polls = 60  # Poll for up to 60 seconds
            poll_count = 0
            
            import time
            while poll_count < max_polls:
                poll_response = httpx.get(
                    result_url,
                    headers={'x-gladia-key': self.api_key},
                    timeout=30.0
                )
                poll_response.raise_for_status()
                result = poll_response.json()
                
                status = result.get('status')
                
                if status == 'done':
                    print(f"  ✓ Transcription completed")
                    break
                elif status == 'error':
                    error_msg = result.get('error', 'Unknown error')
                    raise ValueError(f"Gladia transcription failed: {error_msg}")
                else:
                    print(f"  → Status: {status} (polling {poll_count + 1}/{max_polls})...")
                    time.sleep(1)
                    poll_count += 1
            
            if poll_count >= max_polls:
                raise ValueError("Gladia transcription timeout - exceeded max polling time")
            
            # Step 4: Parse completed result
            result_data = result.get('result', {})
            transcription_obj = result_data.get('transcription', {})
            
            # Get full text
            full_text = transcription_obj.get('full_transcript', '')
            
            # Extract word-level timestamps from utterances
            words = []
            utterances = transcription_obj.get('utterances', [])
            
            print(f"  → Found {len(utterances)} utterances")
            
            for utterance in utterances:
                utterance_words = utterance.get('words', [])
                for word_obj in utterance_words:
                    words.append({
                        'word': word_obj.get('word', '').strip(),
                        'start': float(word_obj.get('start', 0.0)),
                        'end': float(word_obj.get('end', 0.0))
                    })
            
            print(f"  ✓ Parsed {len(words)} words with timestamps")
            
            if not words and full_text:
                print(f"  ⚠ Warning: Got text but no word timestamps - text length: {len(full_text)}")
            
            return ASRResult(text=full_text, words=words)
        
        except httpx.HTTPStatusError as e:
            error_detail = e.response.text
            print(f"  ✗ Gladia API error: {e.response.status_code} - {error_detail}")
            raise ValueError(f"Gladia API error ({e.response.status_code}): {error_detail}")
        except httpx.RequestError as e:
            print(f"  ✗ Network error: {str(e)}")
            raise ValueError(f"Failed to connect to Gladia API: {str(e)}")
        except Exception as e:
            print(f"  ✗ Unexpected error: {str(e)}")
            raise ValueError(f"Gladia transcription failed: {str(e)}")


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
