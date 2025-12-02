export interface TranscriptSegment {
  start: string;
  end: string;
  speaker: string;
  text: string;
}

export interface ProcessAudioResponse {
  transcript: TranscriptSegment[];
  file: string;
}

export interface EnrollStudentResponse {
  success: boolean;
  message: string;
  student_name: string;
}

export interface AudioRecorderState {
  isRecording: boolean;
  recordingTime: number;
  audioBlob: Blob | null;
  audioUrl: string | null;
}
