import os
from pathlib import Path
from dotenv import load_dotenv

# Fix for Windows: Disable symlinks in HuggingFace Hub (prevents permission errors)
os.environ['HF_HUB_DISABLE_SYMLINKS_WARNING'] = '1'
os.environ['HF_HUB_DISABLE_SYMLINKS'] = '1'

# Fix for OpenMP library conflict (common on Windows with PyTorch/SpeechBrain)
os.environ['KMP_DUPLICATE_LIB_OK'] = 'TRUE'

load_dotenv()

# Base directory
BASE_DIR = Path(__file__).resolve().parent

# Storage paths
STORAGE_DIR = BASE_DIR / "storage"
ENROLLMENT_AUDIO_DIR = STORAGE_DIR / "enrollment_audio"
ENROLLMENT_EMBEDDINGS_DIR = STORAGE_DIR / "enrollment_embeddings"
UPLOADS_DIR = STORAGE_DIR / "uploads"
TRANSCRIPTS_DIR = STORAGE_DIR / "transcripts"

# FAISS index and metadata
FAISS_INDEX_PATH = STORAGE_DIR / "speaker_index.faiss"
SPEAKERS_JSON_PATH = STORAGE_DIR / "speakers.json"

# API Settings
GLADIA_API_KEY = os.getenv("GLADIA_API_KEY", "")
SPEAKER_MATCH_THRESHOLD = float(os.getenv("SPEAKER_MATCH_THRESHOLD", "0.70"))

# Ensure directories exist
for directory in [
    ENROLLMENT_AUDIO_DIR,
    ENROLLMENT_EMBEDDINGS_DIR,
    UPLOADS_DIR,
    TRANSCRIPTS_DIR,
]:
    directory.mkdir(parents=True, exist_ok=True)
