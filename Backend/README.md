# Classroom Diarizer Backend

FastAPI backend for classroom speaker diarization system.

## Features

- **Student Enrollment**: Record and store student voice profiles using SpeechBrain ECAPA-TDNN embeddings
- **Speaker Diarization**: Automatic speaker identification in classroom recordings
- **ASR Integration**: Local Whisper ASR with word-level timestamps
- **FAISS Vector Search**: Fast speaker matching using cosine similarity
- **Local Storage**: File-based storage, no cloud dependencies

## Tech Stack

- **FastAPI** - Web framework
- **SpeechBrain** - ECAPA-TDNN speaker embeddings
- **FAISS** - Vector similarity search
- **faster-whisper** - Local ASR engine
- **pydub** - Audio format conversion
- **torch/torchaudio** - Deep learning framework

## Setup

### 1. Create Virtual Environment

```bash
python -m venv venv
venv\Scripts\activate  # Windows
# source venv/bin/activate  # Linux/Mac
```

### 2. Install Dependencies

```bash
pip install -r requirements.txt
```

**Note**: Installing all dependencies may take 10-15 minutes.

### 3. Configuration

Copy `.env.example` to `.env` and configure if needed:

```bash
cp .env.example .env
```

### 4. Run Backend

```bash
python main.py
```

Or using uvicorn directly:

```bash
uvicorn main:app --reload --port 8000
```

Backend will be available at `http://localhost:8000`

## API Endpoints

### POST /enroll_student

Enroll a student's voice profile.

**Request:**
- `student_name` (form field): Student's name
- `file` (file upload): Audio file (10-20 seconds recommended)

**Response:**
```json
{
  "success": true,
  "message": "Successfully enrolled Rohan",
  "student_name": "Rohan"
}
```

### POST /process_audio

Process classroom audio with diarization.

**Request:**
- `file` (file upload): Class recording audio file

**Response:**
```json
{
  "transcript": [
    {
      "start": "00:01",
      "end": "00:05",
      "speaker": "Rohan",
      "text": "Sir I have a question."
    }
  ],
  "file": "/path/to/transcript.json"
}
```

### GET /health

Health check and database stats.

### GET /speakers

Get all enrolled speakers.

## Storage Structure

```
backend/
├── storage/
│   ├── enrollment_audio/      # Student voice samples
│   ├── enrollment_embeddings/ # (unused - embeddings in FAISS)
│   ├── uploads/               # Class recordings
│   ├── transcripts/           # Generated transcripts
│   ├── speaker_index.faiss    # FAISS vector index
│   └── speakers.json          # Speaker metadata
```

## How It Works

### Enrollment Flow

1. Student records 10-20 seconds of voice
2. Audio converted to 16kHz mono WAV
3. ECAPA-TDNN extracts 192-dim embedding vector
4. Embedding normalized and added to FAISS index
5. Metadata saved to `speakers.json`

### Diarization Flow

1. Teacher uploads class recording
2. Whisper ASR transcribes with word timestamps
3. Words grouped into speech segments (max 10s, 1s pause threshold)
4. For each segment:
   - Extract ECAPA embedding
   - Search FAISS for nearest neighbor
   - Match to enrolled speaker if similarity > 0.70
5. Return timestamped transcript with speaker labels

## Troubleshooting

### Model Download

On first run, models will be automatically downloaded:
- SpeechBrain ECAPA-TDNN (~80MB)
- faster-whisper base model (~140MB)

### Memory Requirements

- Minimum 4GB RAM
- 8GB+ recommended for medium/large Whisper models

### CUDA Support

For GPU acceleration, install PyTorch with CUDA:
```bash
pip install torch torchaudio --index-url https://download.pytorch.org/whl/cu118
```

## Development

### Project Structure

```
backend/
├── main.py                  # FastAPI application
├── config.py                # Configuration and paths
├── embedding_extractor.py   # SpeechBrain ECAPA-TDNN
├── speaker_database.py      # FAISS vector database
├── asr_engine.py           # Whisper/Gladia ASR
├── audio_processor.py      # Main processing pipeline
├── utils/
│   └── audio_utils.py      # Audio conversion utilities
└── requirements.txt
```

## License

MIT
