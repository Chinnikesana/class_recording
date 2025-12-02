"""
Gladia-specific audio processor
Uses Gladia ASR instead of Whisper, but same diarization logic
"""
from pathlib import Path
from typing import List
from audio_processor import SpeechSegment, AudioProcessor
from asr_engine import get_asr_engine
from embedding_extractor import get_embedding_extractor
from speaker_database import get_speaker_database
from config import SPEAKER_MATCH_THRESHOLD
from utils.audio_utils import format_timestamp


class GladiaAudioProcessor(AudioProcessor):
    """Audio processor using Gladia ASR + SpeechBrain diarization"""
    
    def __init__(self):
        """Initialize with Gladia ASR engine"""
        try:
            self.asr_engine = get_asr_engine(use_gladia=True)  # Use Gladia
        except ValueError as e:
            # If Gladia API key not set, raise meaningful error
            raise ValueError(f"Gladia configuration error: {str(e)}")
        
        self.embedding_extractor = get_embedding_extractor()
        self.speaker_db = get_speaker_database()
    
    def process_audio(self, audio_path: Path) -> List[SpeechSegment]:
        """
        Process audio file: Gladia ASR + SpeechBrain Diarization
        
        Args:
            audio_path: Path to audio file
        
        Returns:
            List of SpeechSegment objects with speaker labels
        """
        print(f"Processing audio with Gladia: {audio_path.name}")
        
        # Step 1: Run Gladia ASR with word timestamps
        print("→ Running Gladia ASR...")
        try:
            asr_result = self.asr_engine.transcribe(audio_path)
        except Exception as e:
            print(f"✗ Gladia ASR failed: {str(e)}")
            raise
        
        print(f"✓ Transcribed: {len(asr_result.words)} words")
        
        if not asr_result.words:
            print("⚠ No words detected in audio")
            return []
        
        # Step 2: Create speech segments (same logic as Whisper)
        print("→ Creating speech segments...")
        segments = self._create_segments_from_words(asr_result.words)
        print(f"✓ Created {len(segments)} segments")
        
        # Step 3: Extract embeddings and match speakers (same logic as Whisper)
        print("→ Matching speakers with SpeechBrain + FAISS...")
        labeled_segments = []
        
        for seg_start, seg_end, seg_text in segments:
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


def get_gladia_audio_processor() -> GladiaAudioProcessor:
    """
    Get Gladia audio processor instance
    
    Returns:
        GladiaAudioProcessor instance
        
    Raises:
        ValueError: If Gladia API key not configured
    """
    return GladiaAudioProcessor()
