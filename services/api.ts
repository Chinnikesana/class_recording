import axios from 'axios';
import { EnrollStudentResponse, ProcessAudioResponse } from '../types';
// FastAPI backend URL
const API_BASE_URL = (import.meta as any).env?.VITE_API_BASE_URL || 'http://localhost:8000';

const api = axios.create({
  baseURL: API_BASE_URL,
  timeout: 300000, // 5 minutes timeout for processing
});

// Health check endpoint
export const checkHealth = async () => {
  const response = await api.get('/health');
  return response.data;
};

// Get all enrolled speakers
export const getSpeakers = async (): Promise<{ speakers: string[], total: number }> => {
  const response = await api.get('/speakers');
  return response.data;
};

// Enroll a student with their voice sample
export const enrollStudent = async (name: string, audioFile: Blob): Promise<EnrollStudentResponse> => {
  const formData = new FormData();
  formData.append('student_name', name);
  formData.append('file', audioFile, 'enrollment.wav');

  const response = await api.post<EnrollStudentResponse>('/enroll_student', formData, {
    headers: {
      'Content-Type': 'multipart/form-data',
    },
  });
  return response.data;
};

// Process class audio with speaker diarization
export const processClassAudio = async (audioFile: Blob): Promise<ProcessAudioResponse> => {
  const formData = new FormData();
  formData.append('file', audioFile, 'class_session.wav');

  const response = await api.post<ProcessAudioResponse>('/process_audio', formData, {
    headers: {
      'Content-Type': 'multipart/form-data',
    },
  });
  return response.data;
};

// Process class audio with Gladia ASR + speaker diarization
export const processClassAudioGladia = async (audioFile: Blob): Promise<ProcessAudioResponse> => {
  const formData = new FormData();
  formData.append('file', audioFile, 'class_session.wav');

  const response = await api.post<ProcessAudioResponse>('/process_audio_gladia', formData, {
    headers: {
      'Content-Type': 'multipart/form-data',
    },
  });
  return response.data;
};
