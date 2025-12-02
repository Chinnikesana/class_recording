"""
FAISS vector database manager for speaker embeddings
"""
import faiss
import numpy as np
import json
from pathlib import Path
from typing import List, Tuple, Optional, Dict
from config import FAISS_INDEX_PATH, SPEAKERS_JSON_PATH


class SpeakerDatabase:
    """Manage speaker embeddings using FAISS vector database"""
    
    def __init__(self):
        """Initialize or load existing FAISS index and speaker metadata"""
        self.index: Optional[faiss.IndexFlatL2] = None
        self.speakers: Dict[int, str] = {}  # ID -> Speaker Name
        self.embedding_dim = 192  # ECAPA-TDNN default
        
        self._load_or_create()
    
    def _load_or_create(self):
        """Load existing index and metadata or create new ones"""
        if FAISS_INDEX_PATH.exists() and SPEAKERS_JSON_PATH.exists():
            print("Loading existing FAISS index and speaker metadata...")
            self._load_index()
            self._load_speakers()
            print(f"✓ Loaded {len(self.speakers)} enrolled speakers")
        else:
            print("Creating new FAISS index...")
            self._create_index()
            print("✓ New FAISS index created")
    
    def _create_index(self):
        """Create a new FAISS index"""
        # Using L2 distance (Euclidean)
        self.index = faiss.IndexFlatL2(self.embedding_dim)
        self.speakers = {}
        self._save_index()
        self._save_speakers()
    
    def _load_index(self):
        """Load FAISS index from disk"""
        self.index = faiss.read_index(str(FAISS_INDEX_PATH))
        # Determine embedding dimension from index
        if self.index.ntotal > 0:
            self.embedding_dim = self.index.d
    
    def _save_index(self):
        """Save FAISS index to disk"""
        if self.index is not None:
            faiss.write_index(self.index, str(FAISS_INDEX_PATH))
    
    def _load_speakers(self):
        """Load speaker metadata from JSON"""
        with open(SPEAKERS_JSON_PATH, 'r') as f:
            # Convert string keys back to integers
            self.speakers = {int(k): v for k, v in json.load(f).items()}
    
    def _save_speakers(self):
        """Save speaker metadata to JSON"""
        with open(SPEAKERS_JSON_PATH, 'w') as f:
            json.dump(self.speakers, f, indent=2)
    
    def add_speaker(self, name: str, embedding: np.ndarray) -> int:
        """
        Add a new speaker to the database
        
        Args:
            name: Speaker name
            embedding: Speaker embedding vector
        
        Returns:
            Speaker ID (index in FAISS)
        """
        # Ensure embedding is the right shape
        if embedding.ndim == 1:
            embedding = embedding.reshape(1, -1)
        
        # Ensure float32
        embedding = embedding.astype('float32')
        
        # Get next ID
        speaker_id = self.index.ntotal
        
        # Add to FAISS index
        self.index.add(embedding)
        
        # Add to metadata
        self.speakers[speaker_id] = name
        
        # Save to disk
        self._save_index()
        self._save_speakers()
        
        print(f"✓ Added speaker '{name}' with ID {speaker_id}")
        return speaker_id
    
    def search_speaker(self, embedding: np.ndarray, 
                      threshold: float = 0.70) -> Tuple[Optional[str], float]:
        """
        Search for the closest matching speaker
        
        Args:
            embedding: Query embedding vector
            threshold: Similarity threshold (0.0 to 1.0)
        
        Returns:
            Tuple of (speaker_name, similarity_score)
            Returns (None, 0.0) if no match above threshold or database is empty
        """
        if self.index.ntotal == 0:
            return None, 0.0
        
        # Ensure embedding is the right shape
        if embedding.ndim == 1:
            embedding = embedding.reshape(1, -1)
        
        # Ensure float32
        embedding = embedding.astype('float32')
        
        # Search (k=1 for closest match)
        distances, indices = self.index.search(embedding, 1)
        
        distance = distances[0][0]
        speaker_id = indices[0][0]
        
        # Convert L2 distance to similarity score (0 to 1)
        # Lower distance = higher similarity
        # Normalize: similarity = 1 / (1 + distance)
        similarity = 1.0 / (1.0 + distance)
        
        if similarity >= threshold:
            speaker_name = self.speakers[speaker_id]
            return speaker_name, similarity
        else:
            return None, similarity
    
    def get_all_speakers(self) -> List[str]:
        """
        Get list of all enrolled speaker names
        
        Returns:
            List of speaker names
        """
        return list(self.speakers.values())
    
    def speaker_exists(self, name: str) -> bool:
        """
        Check if a speaker with given name already exists
        
        Args:
            name: Speaker name to check
        
        Returns:
            True if speaker exists, False otherwise
        """
        return name in self.speakers.values()
    
    def get_database_stats(self) -> Dict:
        """
        Get database statistics
        
        Returns:
            Dictionary with stats
        """
        return {
            "total_speakers": self.index.ntotal,
            "embedding_dimension": self.embedding_dim,
            "speaker_names": list(self.speakers.values())
        }


# Global instance (lazy loaded)
_speaker_db: Optional[SpeakerDatabase] = None


def get_speaker_database() -> SpeakerDatabase:
    """
    Get or create the global speaker database instance
    
    Returns:
        SpeakerDatabase instance
    """
    global _speaker_db
    if _speaker_db is None:
        _speaker_db = SpeakerDatabase()
    return _speaker_db
