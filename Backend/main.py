"""
FastAPI Backend for Classroom Diarization System

Endpoints:
- POST /enroll_student: Enroll a student's voice
- POST /process_audio: Process class audio with diarization
- GET /health: Health check
- GET /speakers: Get all enrolled speakers
"""
from fastapi import FastAPI, File, UploadFile, Form, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
from pathlib import Path
import shutil
from typing import List, Dict
import json
from datetime import datetime

from config import (
    ENROLLMENT_AUDIO_DIR,
    UPLOADS_DIR,
    TRANSCRIPTS_DIR,
)
from utils.audio_utils import convert_to_wav
from embedding_extractor import get_embedding_extractor
from speaker_database import get_speaker_database
from audio_processor import get_audio_processor
from audio_processor_gladia import get_gladia_audio_processor

# Initialize FastAPI app
app = FastAPI(
    title="Classroom Diarizer API",
    description="Speaker enrollment and diarization for classroom recordings",
    version="1.0.0"
)

# CORS middleware for React frontend
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:5173", "http://localhost:3000"],  # Vite and CRA defaults
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.get("/")
async def root():
    """Root endpoint"""
    return {
        "message": "Classroom Diarizer API",
        "version": "1.0.0",
        "endpoints": [
            "/enroll_student",
            "/process_audio",
            "/process_audio_gladia",
            "/health",
            "/speakers"
        ]
    }


@app.get("/health")
async def health_check():
    """Health check endpoint"""
    speaker_db = get_speaker_database()
    stats = speaker_db.get_database_stats()
    
    return {
        "status": "healthy",
        "database": stats
    }


@app.get("/speakers")
async def get_speakers():
    """Get all enrolled speakers"""
    speaker_db = get_speaker_database()
    speakers = speaker_db.get_all_speakers()
    
    return {
        "speakers": speakers,
        "total": len(speakers)
    }


@app.post("/enroll_student")
async def enroll_student(
    student_name: str = Form(...),
    file: UploadFile = File(...)
):
    """
    Enroll a student's voice
    
    Args:
        student_name: Name of the student
        file: Audio file (WAV, MP3, etc.)
    
    Returns:
        Success status and enrolled student name
    """
    try:
        print(f"\n{'='*60}")
        print(f"ENROLLMENT REQUEST: {student_name}")
        print(f"{'='*60}")
        
        # Validate student name
        if not student_name or not student_name.strip():
            raise HTTPException(status_code=400, detail="Student name is required")
        
        student_name = student_name.strip()
        
        # Check if student already exists
        speaker_db = get_speaker_database()
        if speaker_db.speaker_exists(student_name):
            return JSONResponse(
                status_code=200,
                content={
                    "success": False,
                    "message": f"Student '{student_name}' is already enrolled. Please use a different name or re-enroll.",
                    "student_name": student_name
                }
            )
        
        # Save uploaded file
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        upload_path = ENROLLMENT_AUDIO_DIR / f"{student_name}_{timestamp}_upload.wav"
        
        with open(upload_path, "wb") as f:
            shutil.copyfileobj(file.file, f)
        
        print(f"→ Saved uploaded file: {upload_path.name}")
        
        # Convert to WAV if needed
        wav_path = ENROLLMENT_AUDIO_DIR / f"{student_name}.wav"
        convert_to_wav(upload_path, wav_path, sample_rate=16000, channels=1)
        print(f"→ Converted to WAV: {wav_path.name}")
        
        # Extract embedding
        print(f"→ Extracting speaker embedding...")
        extractor = get_embedding_extractor()
        embedding = extractor.extract_embedding(wav_path)
        print(f"✓ Embedding extracted: shape {embedding.shape}")
        
        # Add to database
        speaker_id = speaker_db.add_speaker(student_name, embedding)
        
        print(f"✓ ENROLLMENT SUCCESSFUL: {student_name} (ID: {speaker_id})")
        print(f"{'='*60}\n")
        
        return {
            "success": True,
            "message": f"Successfully enrolled {student_name}",
            "student_name": student_name
        }
    
    except HTTPException:
        raise
    except Exception as e:
        print(f"✗ ENROLLMENT FAILED: {str(e)}")
        print(f"{'='*60}\n")
        raise HTTPException(status_code=500, detail=f"Enrollment failed: {str(e)}")


@app.post("/process_audio")
async def process_audio(file: UploadFile = File(...)):
    """
    Process class audio with speaker diarization
    
    Args:
        file: Audio file of the class session
    
    Returns:
        Transcript with speaker labels and timestamps
    """
    try:
        print(f"\n{'='*60}")
        print(f"PROCESSING CLASS AUDIO")
        print(f"{'='*60}")
        
        # Save uploaded file
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        upload_path = UPLOADS_DIR / f"class_{timestamp}_upload.wav"
        
        with open(upload_path, "wb") as f:
            shutil.copyfileobj(file.file, f)
        
        print(f"→ Saved uploaded file: {upload_path.name}")
        
        # Convert to WAV
        wav_path = UPLOADS_DIR / f"class_{timestamp}.wav"
        convert_to_wav(upload_path, wav_path, sample_rate=16000, channels=1)
        print(f"→ Converted to WAV: {wav_path.name}")
        
        # Process audio (ASR + Diarization)
        processor = get_audio_processor()
        segments = processor.process_audio(wav_path)
        
        # Convert to JSON format
        transcript = [seg.to_dict() for seg in segments]
        
        # Save transcript to file
        transcript_path = TRANSCRIPTS_DIR / f"transcript_{timestamp}.json"
        with open(transcript_path, 'w') as f:
            json.dump(transcript, f, indent=2)
        
        # Also save as readable text
        text_path = TRANSCRIPTS_DIR / f"transcript_{timestamp}.txt"
        with open(text_path, 'w') as f:
            for seg in segments:
                f.write(f"[{seg.to_dict()['start']} - {seg.to_dict()['end']}] {seg.speaker}: {seg.text}\n")
        
        print(f"✓ Saved transcript: {transcript_path.name}")
        print(f"✓ PROCESSING COMPLETE: {len(segments)} segments")
        print(f"{'='*60}\n")
        
        return {
            "transcript": transcript,
            "file": str(transcript_path)
        }
    
    except Exception as e:
        print(f"✗ PROCESSING FAILED: {str(e)}")
        print(f"{'='*60}\n")
        raise HTTPException(status_code=500, detail=f"Processing failed: {str(e)}")


@app.post("/process_audio_gladia")
async def process_audio_gladia(file: UploadFile = File(...)):
    """
    Process class audio with Gladia ASR + speaker diarization
    
    Uses Gladia API for transcription but same SpeechBrain + FAISS 
    speaker matching as the Whisper endpoint.
    
    Args:
        file: Audio file of the class session
    
    Returns:
        Transcript with speaker labels and timestamps
    """
    try:
        print(f"\n{'='*60}")
        print(f"PROCESSING CLASS AUDIO (GLADIA ASR)")
        print(f"{'='*60}")
        
        # Save uploaded file
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        upload_path = UPLOADS_DIR / f"class_gladia_{timestamp}_upload.wav"
        
        with open(upload_path, "wb") as f:
            shutil.copyfileobj(file.file, f)
        
        print(f"→ Saved uploaded file: {upload_path.name}")
        
        # Convert to WAV
        wav_path = UPLOADS_DIR / f"class_gladia_{timestamp}.wav"
        convert_to_wav(upload_path, wav_path, sample_rate=16000, channels=1)
        print(f"→ Converted to WAV: {wav_path.name}")
        
        # Process audio (Gladia ASR + SpeechBrain Diarization)
        try:
            processor = get_gladia_audio_processor()
        except ValueError as e:
            # Gladia API key not configured
            raise HTTPException(status_code=400, detail=str(e))
        
        segments = processor.process_audio(wav_path)
        
        # Convert to JSON format
        transcript = [seg.to_dict() for seg in segments]
        
        # Save transcript to file
        transcript_path = TRANSCRIPTS_DIR / f"transcript_gladia_{timestamp}.json"
        with open(transcript_path, 'w') as f:
            json.dump(transcript, f, indent=2)
        
        # Also save as readable text
        text_path = TRANSCRIPTS_DIR / f"transcript_gladia_{timestamp}.txt"
        with open(text_path, 'w') as f:
            for seg in segments:
                f.write(f"[{seg.to_dict()['start']} - {seg.to_dict()['end']}] {seg.speaker}: {seg.text}\n")
        
        print(f"✓ Saved transcript: {transcript_path.name}")
        print(f"✓ PROCESSING COMPLETE: {len(segments)} segments")
        print(f"{'='*60}\n")
        
        return {
            "transcript": transcript,
            "file": str(transcript_path),
            "engine": "gladia"
        }
    
    except HTTPException:
        raise
    except Exception as e:
        print(f"✗ GLADIA PROCESSING FAILED: {str(e)}")
        print(f"{'='*60}\n")
        raise HTTPException(status_code=500, detail=f"Gladia processing failed: {str(e)}")


if __name__ == "__main__":
    import uvicorn
    
    print("""
    ╔══════════════════════════════════════════════════════════╗
    ║          Classroom Diarizer - FastAPI Backend           ║
    ╚══════════════════════════════════════════════════════════╝
    """)
    
    uvicorn.run(app, host="0.0.0.0", port=8000, log_level="info")
