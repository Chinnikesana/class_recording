"""
Audio processing utilities for format conversion and preprocessing
"""
import os
from pathlib import Path
from pydub import AudioSegment
import soundfile as sf
import numpy as np


def convert_to_wav(input_path: Path, output_path: Path, 
                   sample_rate: int = 16000, channels: int = 1) -> Path:
    """
    Convert any audio file to WAV format with specified sample rate and channels
    
    Args:
        input_path: Path to input audio file
        output_path: Path to save converted WAV file
        sample_rate: Target sample rate (default 16kHz for speech)
        channels: Number of channels (1=mono, 2=stereo)
    
    Returns:
        Path to the converted WAV file
    """
    audio = AudioSegment.from_file(str(input_path))
    
    # Convert to mono if requested
    if channels == 1:
        audio = audio.set_channels(1)
    
    # Set sample rate
    audio = audio.set_frame_rate(sample_rate)
    
    # Export as WAV
    audio.export(str(output_path), format="wav")
    return output_path


def get_audio_duration(audio_path: Path) -> float:
    """
    Get duration of audio file in seconds
    
    Args:
        audio_path: Path to audio file
    
    Returns:
        Duration in seconds
    """
    audio = AudioSegment.from_file(str(audio_path))
    return len(audio) / 1000.0  # Convert milliseconds to seconds


def extract_audio_segment(audio_path: Path, start_ms: int, end_ms: int, 
                         output_path: Path) -> Path:
    """
    Extract a segment from an audio file
    
    Args:
        audio_path: Path to source audio file
        start_ms: Start time in milliseconds
        end_ms: End time in milliseconds
        output_path: Path to save extracted segment
    
    Returns:
        Path to the extracted segment
    """
    audio = AudioSegment.from_file(str(audio_path))
    segment = audio[start_ms:end_ms]
    segment.export(str(output_path), format="wav")
    return output_path


def load_audio_array(audio_path: Path, sample_rate: int = 16000) -> tuple:
    """
    Load audio file as numpy array
    
    Args:
        audio_path: Path to audio file
        sample_rate: Desired sample rate
    
    Returns:
        Tuple of (audio_array, sample_rate)
    """
    data, sr = sf.read(str(audio_path))
    
    # Convert to mono if stereo
    if len(data.shape) > 1:
        data = np.mean(data, axis=1)
    
    return data, sr


def format_timestamp(seconds: float) -> str:
    """
    Format seconds to HH:MM:SS or MM:SS
    
    Args:
        seconds: Time in seconds
    
    Returns:
        Formatted timestamp string
    """
    hours = int(seconds // 3600)
    minutes = int((seconds % 3600) // 60)
    secs = int(seconds % 60)
    
    if hours > 0:
        return f"{hours:02d}:{minutes:02d}:{secs:02d}"
    else:
        return f"{minutes:02d}:{secs:02d}"
