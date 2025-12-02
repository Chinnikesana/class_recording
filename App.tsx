import React, { useState } from 'react';
import { Toaster, toast } from 'react-hot-toast';
import { RecorderInterface } from './components/RecorderInterface';
import { TranscriptView } from './components/TranscriptView';
import { enrollStudent, processClassAudio } from './services/api';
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

  // Classroom State
  const [isProcessingClass, setIsProcessingClass] = useState(false);
  const [transcript, setTranscript] = useState<TranscriptSegment[]>([]);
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

  const handleClassProcessing = async (blob: Blob) => {
    setIsProcessingClass(true);
    setProcessError(null);
    
    // Show loading toast
    const loadingToast = toast.loading('Processing class audio... This may take a minute.');
    
    try {
      const response = await processClassAudio(blob);
      
      // Dismiss loading toast
      toast.dismiss(loadingToast);
      
      // Update transcript immediately
      setTranscript(response.transcript);
      
      // Show success toast with transcript info
      const segmentCount = response.transcript.length;
      const speakerCount = new Set(response.transcript.map(s => s.speaker)).size;
      
      toast.success(
        `🎉 Transcript ready! Found ${segmentCount} segments from ${speakerCount} speaker(s).`,
        {
          duration: 5000,
          icon: '📝',
        }
      );
      
    } catch (err) {
      console.error(err);
      toast.dismiss(loadingToast);
      
      const errorMsg = 'Failed to process audio. Please try again or check backend connection.';
      setProcessError(errorMsg);
      toast.error(errorMsg, {
        duration: 5000,
      });
    } finally {
      setIsProcessingClass(false);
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
              className={`flex items-center gap-2 px-4 py-1.5 rounded-md text-sm font-medium transition-all ${
                activeTab === Tab.ENROLLMENT 
                  ? 'bg-white text-indigo-600 shadow-sm' 
                  : 'text-slate-600 hover:text-slate-900'
              }`}
            >
              <GraduationCap size={16} />
              Enrollment
            </button>
            <button
              onClick={() => setActiveTab(Tab.CLASSROOM)}
              className={`flex items-center gap-2 px-4 py-1.5 rounded-md text-sm font-medium transition-all ${
                activeTab === Tab.CLASSROOM 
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
              <div className={`mt-4 p-4 rounded-lg flex items-center gap-3 ${
                enrollmentStatus.type === 'success' ? 'bg-green-50 text-green-700 border border-green-200' : 'bg-red-50 text-red-700 border border-red-200'
              }`}>
                {enrollmentStatus.type === 'success' ? <CheckCircle2 size={20} /> : <AlertCircle size={20} />}
                <p className="text-sm font-medium">{enrollmentStatus.message}</p>
              </div>
            )}
          </div>
        )}

        {/* CLASSROOM RECORDING SECTION */}
        {activeTab === Tab.CLASSROOM && (
          <div className="grid grid-cols-1 lg:grid-cols-12 gap-8 h-[calc(100vh-140px)] animate-in fade-in slide-in-from-bottom-4 duration-500">
            
            {/* Left Col: Recorder */}
            <div className="lg:col-span-5 flex flex-col gap-6">
              <div>
                <h2 className="text-2xl font-bold text-slate-800">Class Recording</h2>
                <p className="text-slate-500 mt-2">Record the session to generate a diarized transcript.</p>
              </div>

              <RecorderInterface 
                label="Active Session" 
                onAudioReady={handleClassProcessing}
                isProcessing={isProcessingClass}
              />
              
              <div className="p-4 bg-blue-50 border border-blue-100 rounded-xl text-sm text-blue-800">
                <p className="font-semibold mb-1 flex items-center gap-2"><AlertCircle size={16}/> Note</p>
                Processing may take a minute depending on the recording length. The backend will perform ASR and match speakers against enrolled profiles.
              </div>
              
              {processError && (
                 <div className="p-4 bg-red-50 border border-red-200 rounded-xl text-sm text-red-700 flex items-start gap-2">
                    <AlertCircle size={16} className="mt-0.5 shrink-0" />
                    {processError}
                 </div>
              )}
            </div>

            {/* Right Col: Transcript */}
            <div className="lg:col-span-7 bg-white rounded-2xl shadow-sm border border-slate-200 p-6 h-full flex flex-col">
              <TranscriptView segments={transcript} />
            </div>

          </div>
        )}
      </main>
    </div>
  );
}

export default App;
