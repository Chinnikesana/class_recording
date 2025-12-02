import React, { useState } from 'react';
import { Toaster, toast } from 'react-hot-toast';
import { RecorderInterface } from './components/RecorderInterface';
import { ComparisonTranscriptView } from './components/ComparisonTranscriptView';
import { enrollStudent, processClassAudio, processClassAudioGladia } from './services/api';
import { TranscriptSegment } from './types';
import { Users, BookOpen, GraduationCap, CheckCircle2, AlertCircle } from 'lucide-react';

// Tabs
enum Tab {
  ENROLLMENT = 'enrollment',
  CLASSROOM = 'classroom'
}

function App() {
  const [activeTab, setActiveTab] = useState<Tab>(Tab.ENROLLMENT);

  // Enrollment State
  const [studentName, setStudentName] = useState('');
  const [enrollmentStatus, setEnrollmentStatus] = useState<{ type: 'success' | 'error', message: string } | null>(null);
  const [isEnrolling, setIsEnrolling] = useState(false);

  // Classroom State - Separate for Whisper and Gladia
  const [isProcessingWhisper, setIsProcessingWhisper] = useState(false);
  const [isProcessingGladia, setIsProcessingGladia] = useState(false);
  const [whisperTranscript, setWhisperTranscript] = useState<TranscriptSegment[]>([]);
  const [gladiaTranscript, setGladiaTranscript] = useState<TranscriptSegment[]>([]);
  const [recordedAudio, setRecordedAudio] = useState<Blob | null>(null);
  const [processError, setProcessError] = useState<string | null>(null);

  const handleEnrollment = async (blob: Blob) => {
    if (!studentName.trim()) {
      const errorMsg = 'Please enter a student name first.';
      setEnrollmentStatus({ type: 'error', message: errorMsg });
      toast.error(errorMsg);
      return;
    }

    setIsEnrolling(true);
    setEnrollmentStatus(null);

    // Show loading toast
    const loadingToast = toast.loading('Processing voice enrollment...');

    try {
      const response = await enrollStudent(studentName, blob);

      // Dismiss loading toast
      toast.dismiss(loadingToast);

      if (response.success) {
        const successMsg = `✅ Successfully enrolled ${response.student_name}! Voice profile stored in database.`;
        setEnrollmentStatus({ type: 'success', message: successMsg });

        // Show success toast
        toast.success(successMsg, {
          duration: 4000,
          icon: '🎤',
        });

        setStudentName(''); // Clear input on success
      } else {
        const errorMsg = response.message || 'Enrollment failed.';
        setEnrollmentStatus({ type: 'error', message: errorMsg });
        toast.error(errorMsg);
      }
    } catch (err) {
      console.error(err);
      toast.dismiss(loadingToast);

      const errorMsg = 'Failed to connect to backend. Is FastAPI running?';
      setEnrollmentStatus({ type: 'error', message: errorMsg });
      toast.error(errorMsg, {
        duration: 5000,
      });
    } finally {
      setIsEnrolling(false);
    }
  };

  const handleWhisperProcessing = async (blob: Blob) => {
    setIsProcessingWhisper(true);
    setProcessError(null);

    const loadingToast = toast.loading('Processing with Whisper ASR...');

    try {
      const response = await processClassAudio(blob);
      toast.dismiss(loadingToast);

      setWhisperTranscript(response.transcript);

      const segmentCount = response.transcript.length;
      const speakerCount = new Set(response.transcript.map(s => s.speaker)).size;

      toast.success(
        `✅ Whisper complete! Found ${segmentCount} segments from ${speakerCount} speaker(s).`,
        {
          duration: 4000,
          icon: '🎙️',
        }
      );
    } catch (err) {
      console.error(err);
      toast.dismiss(loadingToast);

      const errorMsg = 'Whisper processing failed. Check backend connection.';
      setProcessError(errorMsg);
      toast.error(errorMsg, { duration: 5000 });
    } finally {
      setIsProcessingWhisper(false);
    }
  };

  const handleGladiaProcessing = async (blob: Blob) => {
    setIsProcessingGladia(true);
    setProcessError(null);

    const loadingToast = toast.loading('Processing with Gladia ASR...');

    try {
      const response = await processClassAudioGladia(blob);
      toast.dismiss(loadingToast);

      setGladiaTranscript(response.transcript);

      const segmentCount = response.transcript.length;
      const speakerCount = new Set(response.transcript.map(s => s.speaker)).size;

      toast.success(
        `✅ Gladia complete! Found ${segmentCount} segments from ${speakerCount} speaker(s).`,
        {
          duration: 4000,
          icon: '☁️',
        }
      );
    } catch (err) {
      console.error(err);
      toast.dismiss(loadingToast);

      const errorMsg = 'Gladia processing failed. Check API key and backend connection.';
      setProcessError(errorMsg);
      toast.error(errorMsg, { duration: 5000 });
    } finally {
      setIsProcessingGladia(false);
    }
  };

  return (
    <div className="min-h-screen bg-slate-50 flex flex-col">
      {/* Toast Notifications Container */}
      <Toaster
        position="top-right"
        toastOptions={{
          success: {
            style: {
              background: '#10b981',
              color: '#fff',
            },
          },
          error: {
            style: {
              background: '#ef4444',
              color: '#fff',
            },
          },
          loading: {
            style: {
              background: '#3b82f6',
              color: '#fff',
            },
          },
        }}
      />

      {/* Header */}
      <header className="bg-white border-b border-slate-200 sticky top-0 z-10">
        <div className="max-w-6xl mx-auto px-4 sm:px-6 lg:px-8 h-16 flex items-center justify-between">
          <div className="flex items-center gap-2">
            <div className="bg-indigo-600 p-2 rounded-lg text-white">
              <BookOpen size={20} />
            </div>
            <h1 className="text-xl font-bold text-slate-900 tracking-tight">ClassDiarizer</h1>
          </div>

          <div className="flex bg-slate-100 p-1 rounded-lg">
            <button
              onClick={() => setActiveTab(Tab.ENROLLMENT)}
              className={`flex items-center gap-2 px-4 py-1.5 rounded-md text-sm font-medium transition-all ${activeTab === Tab.ENROLLMENT
                ? 'bg-white text-indigo-600 shadow-sm'
                : 'text-slate-600 hover:text-slate-900'
                }`}
            >
              <GraduationCap size={16} />
              Enrollment
            </button>
            <button
              onClick={() => setActiveTab(Tab.CLASSROOM)}
              className={`flex items-center gap-2 px-4 py-1.5 rounded-md text-sm font-medium transition-all ${activeTab === Tab.CLASSROOM
                ? 'bg-white text-indigo-600 shadow-sm'
                : 'text-slate-600 hover:text-slate-900'
                }`}
            >
              <Users size={16} />
              Classroom
            </button>
          </div>
        </div>
      </header>

      {/* Main Content */}
      <main className="flex-1 max-w-6xl w-full mx-auto px-4 sm:px-6 lg:px-8 py-8">

        {/* ENROLLMENT SECTION */}
        {activeTab === Tab.ENROLLMENT && (
          <div className="max-w-lg mx-auto animate-in fade-in slide-in-from-bottom-4 duration-500">
            <div className="mb-6 text-center">
              <h2 className="text-2xl font-bold text-slate-800">Student Enrollment</h2>
              <p className="text-slate-500 mt-2">Record a voice sample to create a speaker profile.</p>
            </div>

            <div className="bg-white rounded-2xl shadow-sm border border-slate-200 overflow-hidden">
              <div className="p-6 border-b border-slate-100 bg-slate-50/50">
                <label className="block text-sm font-medium text-slate-700 mb-2">Student Name</label>
                <input
                  type="text"
                  value={studentName}
                  onChange={(e) => setStudentName(e.target.value)}
                  placeholder="e.g. Rohan Sharma"
                  className="w-full px-4 py-2.5 rounded-lg border border-slate-300 focus:ring-2 focus:ring-indigo-500 focus:border-indigo-500 outline-none transition-all"
                />
              </div>

              <div className="p-6">
                <RecorderInterface
                  label="Record Voice Sample (10-20s)"
                  onAudioReady={handleEnrollment}
                  isProcessing={isEnrolling}
                />
              </div>
            </div>

            {/* Notifications */}
            {enrollmentStatus && (
              <div className={`mt-4 p-4 rounded-lg flex items-center gap-3 ${enrollmentStatus.type === 'success' ? 'bg-green-50 text-green-700 border border-green-200' : 'bg-red-50 text-red-700 border border-red-200'
                }`}>
                {enrollmentStatus.type === 'success' ? <CheckCircle2 size={20} /> : <AlertCircle size={20} />}
                <p className="text-sm font-medium">{enrollmentStatus.message}</p>
              </div>
            )}
          </div>
        )}

        {/* CLASSROOM RECORDING SECTION */}
        {activeTab === Tab.CLASSROOM && (
          <div className="flex flex-col gap-6 animate-in fade-in slide-in-from-bottom-4 duration-500">

            {/* Top: Recording Interface & Controls */}
            <div className="grid grid-cols-1 lg:grid-cols-2 gap-6">
              {/* Recorder */}
              <div className="bg-white rounded-2xl shadow-sm border border-slate-200 p-6">
                <h2 className="text-xl font-bold text-slate-800 mb-2">Class Recording</h2>
                <p className="text-slate-500 mb-4">Record the session to generate diarized transcripts.</p>
                <RecorderInterface
                  label="Active Session"
                  onAudioReady={(blob) => setRecordedAudio(blob)}
                  isProcessing={isProcessingWhisper || isProcessingGladia}
                  onBlobChange={(blob) => setRecordedAudio(blob)}
                />
              </div>

              {/* Processing Buttons */}
              <div className="bg-white rounded-2xl shadow-sm border border-slate-200 p-6 flex flex-col justify-center gap-4">
                <h3 className="text-lg font-semibold text-slate-800">Process with ASR Engine</h3>
                <p className="text-sm text-slate-500 mb-2">Choose which transcription engine to use:</p>

                <button
                  onClick={() => {
                    if (recordedAudio) {
                      handleWhisperProcessing(recordedAudio);
                    } else {
                      toast.error('Please record audio first');
                    }
                  }}
                  disabled={isProcessingWhisper || isProcessingGladia}
                  className="flex items-center justify-center gap-2 px-6 py-3 bg-indigo-600 hover:bg-indigo-700 text-white rounded-lg font-medium transition-colors disabled:opacity-50 disabled:cursor-not-allowed"
                >
                  {isProcessingWhisper ? (
                    <>
                      <div className="animate-spin rounded-full h-5 w-5 border-b-2 border-white"></div>
                      Processing with Whisper...
                    </>
                  ) : (
                    <>
                      🎙️ Process with Whisper
                    </>
                  )}
                </button>

                <button
                  onClick={() => {
                    if (recordedAudio) {
                      handleGladiaProcessing(recordedAudio);
                    } else {
                      toast.error('Please record audio first');
                    }
                  }}
                  disabled={isProcessingWhisper || isProcessingGladia}
                  className="flex items-center justify-center gap-2 px-6 py-3 bg-blue-600 hover:bg-blue-700 text-white rounded-lg font-medium transition-colors disabled:opacity-50 disabled:cursor-not-allowed"
                >
                  {isProcessingGladia ? (
                    <>
                      <div className="animate-spin rounded-full h-5 w-5 border-b-2 border-white"></div>
                      Processing with Gladia...
                    </>
                  ) : (
                    <>
                      ☁️ Process with Gladia
                    </>
                  )}
                </button>

                <div className="p-3 bg-blue-50 border border-blue-100 rounded-lg text-xs text-blue-800 mt-2">
                  <p className="font-semibold mb-1 flex items-center gap-1">
                    <AlertCircle size={14} /> Note
                  </p>
                  Both engines use the same speaker matching. Compare transcription quality side-by-side!
                </div>

                {processError && (
                  <div className="p-3 bg-red-50 border border-red-200 rounded-lg text-sm text-red-700 flex items-start gap-2">
                    <AlertCircle size={16} className="mt-0.5 shrink-0" />
                    {processError}
                  </div>
                )}
              </div>
            </div>

            {/* Bottom: Split-pane Comparison View */}
            <ComparisonTranscriptView
              whisperSegments={whisperTranscript}
              gladiaSegments={gladiaTranscript}
              isProcessingWhisper={isProcessingWhisper}
              isProcessingGladia={isProcessingGladia}
            />

          </div>
        )}
      </main>
    </div>
  );
}

export default App;
