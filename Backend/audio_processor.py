"""
Audio processing and diarization module
Combines ASR, VAD, speaker embedding, and alignment
"""
from pathlib import Path
from typing import List, Dict, Tuple
import numpy as np
from utils.audio_utils import format_timestamp, get_audio_duration
from asr_engine import get_asr_engine, ASRResult
from embedding_extractor import get_embedding_extractor
from speaker_database import get_speaker_database
from config import SPEAKER_MATCH_THRESHOLD


class SpeechSegment:
    """Represents a speech segment with speaker and text"""
    
    def __init__(self, start: float, end: float, speaker: str, text: str):
        self.start = start
        self.end = end
        self.speaker = speaker
        self.text = text
    
    def to_dict(self) -> Dict:
        """Convert to dictionary for JSON serialization"""
        return {
            "start": format_timestamp(self.start),
            "end": format_timestamp(self.end),
            "speaker": self.speaker,
            "text": self.text
        }


class AudioProcessor:
    """Main audio processing and diarization class"""
    
    def __init__(self):
        self.asr_engine = get_asr_engine(use_gladia=False)  # Use local Whisper
        self.embedding_extractor = get_embedding_extractor()
        self.speaker_db = get_speaker_database()
    
    def process_audio(self, audio_path: Path) -> List[SpeechSegment]:
        """
        Process audio file: ASR + Diarization
        
        Args:
            audio_path: Path to audio file
        
        Returns:
            List of SpeechSegment objects with speaker labels
        """
        print(f"Processing audio: {audio_path.name}")
        
        # Step 1: Run ASR with word timestamps
        print("→ Running ASR...")
        asr_result = self.asr_engine.transcribe(audio_path)
        print(f"✓ Transcribed: {len(asr_result.words)} words")
        
        if not asr_result.words:
            print("⚠ No words detected in audio")
            return []
        
        # Step 2: Create speech segments (group words into reasonable chunks)
        print("→ Creating speech segments...")
        segments = self._create_segments_from_words(asr_result.words)
        print(f"✓ Created {len(segments)} segments")
        
        # Step 3: Extract embeddings and match speakers
        print("→ Matching speakers...")
        labeled_segments = []
        
        for seg_start, seg_end, seg_text in segments:
            # Extract embedding for this segment
            try:
                embedding = self.embedding_extractor.extract_embedding_from_segment(
                    audio_path, seg_start, seg_end
                )
                
                # Match to enrolled speaker
                speaker_name, similarity = self.speaker_db.search_speaker(
                    embedding, threshold=SPEAKER_MATCH_THRESHOLD
                )
                
                if speaker_name is None:
                    speaker_name = "Unknown"
                    print(f"  Segment {format_timestamp(seg_start)}-{format_timestamp(seg_end)}: Unknown (similarity: {similarity:.2f})")
                else:
                    print(f"  Segment {format_timestamp(seg_start)}-{format_timestamp(seg_end)}: {speaker_name} (similarity: {similarity:.2f})")
                
                labeled_segments.append(
                    SpeechSegment(seg_start, seg_end, speaker_name, seg_text)
                )
            
            except Exception as e:
                print(f"  ⚠ Error processing segment {seg_start}-{seg_end}: {e}")
                labeled_segments.append(
                    SpeechSegment(seg_start, seg_end, "Unknown", seg_text)
                )
        
        print(f"✓ Processing complete: {len(labeled_segments)} labeled segments")
        return labeled_segments
    
    def _create_segments_from_words(self, 
                                    words: List[Dict],
                                    max_gap: float = 1.0,
                                    max_segment_duration: float = 10.0) -> List[Tuple[float, float, str]]:
        """
        Group words into speech segments based on pauses
        
        Args:
            words: List of word dictionaries with 'word', 'start', 'end'
            max_gap: Maximum gap between words to consider them in same segment (seconds)
            max_segment_duration: Maximum segment duration (seconds)
        
        Returns:
            List of tuples (start_time, end_time, text)
        """
        if not words:
            return []
        
        segments = []
        current_words = [words[0]]
        current_start = words[0]['start']
        
        for i in range(1, len(words)):
            prev_word = words[i - 1]
            curr_word = words[i]
            
            gap = curr_word['start'] - prev_word['end']
            segment_duration = curr_word['end'] - current_start
            
            # Start new segment if gap is too large or segment is too long
            if gap > max_gap or segment_duration > max_segment_duration:
                # Save current segment
                segment_text = ' '.join([w['word'] for w in current_words])
                segment_end = current_words[-1]['end']
                segments.append((current_start, segment_end, segment_text))
                
                # Start new segment
                current_words = [curr_word]
                current_start = curr_word['start']
            else:
                current_words.append(curr_word)
        
        # Add final segment
        if current_words:
            segment_text = ' '.join([w['word'] for w in current_words])
            segment_end = current_words[-1]['end']
            segments.append((current_start, segment_end, segment_text))
        
        return segments


def get_audio_processor() -> AudioProcessor:
    """
    Get audio processor instance
    
    Returns:
        AudioProcessor instance
    """
    return AudioProcessor()
