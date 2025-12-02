"""
Speaker embedding extraction using SpeechBrain ECAPA-TDNN model
"""
import os
# Fix for Windows symlink permission error
os.environ['HF_HUB_DISABLE_SYMLINKS_WARNING'] = '1'
os.environ['HF_HUB_DISABLE_SYMLINKS'] = '1'

import torch
import torchaudio
from speechbrain.inference.speaker import EncoderClassifier
from pathlib import Path
import numpy as np
from typing import Optional



class SpeakerEmbeddingExtractor:
    """Extract speaker embeddings using ECAPA-TDNN"""
    
    def __init__(self, device: Optional[str] = None):
        """
        Initialize the embedding extractor
        
        Args:
            device: Device to run model on ('cpu', 'cuda', or None for auto-detect)
        """
        if device is None:
            self.device = "cuda" if torch.cuda.is_available() else "cpu"
        else:
            self.device = device
        
        print(f"Loading SpeechBrain ECAPA-TDNN model on {self.device}...")
        
        # Load pre-trained ECAPA-TDNN model
        self.model = EncoderClassifier.from_hparams(
            source="speechbrain/spkrec-ecapa-voxceleb",
            savedir="pretrained_models/spkrec-ecapa-voxceleb",
            run_opts={"device": self.device}
        )
        
        print("✓ Model loaded successfully")
    
    def extract_embedding(self, audio_path: Path) -> np.ndarray:
        """
        Extract speaker embedding from audio file
        
        Args:
            audio_path: Path to audio file (WAV format recommended)
        
        Returns:
            Embedding vector as numpy array (typically 192-dimensional)
        """
        # Load audio
        signal, fs = torchaudio.load(str(audio_path))
        
        # Ensure mono
        if signal.shape[0] > 1:
            signal = torch.mean(signal, dim=0, keepdim=True)
        
        # Extract embedding
        with torch.no_grad():
            embedding = self.model.encode_batch(signal)
            embedding_np = embedding.squeeze().cpu().numpy()
        
        # Normalize embedding
        embedding_np = embedding_np / np.linalg.norm(embedding_np)
        
        return embedding_np
    
    def extract_embedding_from_segment(self, 
                                       audio_path: Path, 
                                       start_sec: float, 
                                       end_sec: float) -> np.ndarray:
        """
        Extract embedding from a specific audio segment
        
        Args:
            audio_path: Path to audio file
            start_sec: Segment start time in seconds
            end_sec: Segment end time in seconds
        
        Returns:
            Embedding vector as numpy array
        """
        # Load full audio
        signal, fs = torchaudio.load(str(audio_path))
        
        # Ensure mono
        if signal.shape[0] > 1:
            signal = torch.mean(signal, dim=0, keepdim=True)
        
        # Extract segment
        start_frame = int(start_sec * fs)
        end_frame = int(end_sec * fs)
        segment = signal[:, start_frame:end_frame]
        
        # Minimum length check (at least 0.5 seconds)
        min_length = int(0.5 * fs)
        if segment.shape[1] < min_length:
            # Pad if too short
            padding = min_length - segment.shape[1]
            segment = torch.nn.functional.pad(segment, (0, padding))
        
        # Extract embedding
        with torch.no_grad():
            embedding = self.model.encode_batch(segment)
            embedding_np = embedding.squeeze().cpu().numpy()
        
        # Normalize
        embedding_np = embedding_np / np.linalg.norm(embedding_np)
        
        return embedding_np


# Global instance (lazy loaded)
_extractor: Optional[SpeakerEmbeddingExtractor] = None


def get_embedding_extractor() -> SpeakerEmbeddingExtractor:
    """
    Get or create the global embedding extractor instance
    
    Returns:
        SpeakerEmbeddingExtractor instance
    """
    global _extractor
    if _extractor is None:
        _extractor = SpeakerEmbeddingExtractor()
    return _extractor
