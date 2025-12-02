```typescript
import React, { useEffect } from 'react';
import { Mic, Square, Play, Trash2, RefreshCw } from 'lucide-react';
import { useAudioRecorder } from '../hooks/useAudioRecorder';

interface RecorderInterfaceProps {
  label: string;
  onAudioReady: (blob: Blob) => void;
  isProcessing?: boolean;
  onBlobChange?: (blob: Blob | null) => void; // New prop to expose blob changes
}

export const RecorderInterface: React.FC<RecorderInterfaceProps> = ({
  label,
  onAudioReady,
  isProcessing = false,
  onBlobChange
}) => {
  const {
    isRecording,
    recordingTime,
    audioUrl,
    audioBlob,
    startRecording,
    stopRecording,
    clearRecording,
    error
  } = useAudioRecorder();

  // Notify parent when audioBlob changes
  useEffect(() => {
    if (onBlobChange) {
      onBlobChange(audioBlob);
    }
  }, [audioBlob, onBlobChange]);

  const formatTime = (seconds: number) => {
    const mins = Math.floor(seconds / 60);
    const secs = seconds % 60;
    return `${ mins.toString().padStart(2, '0') }:${ secs.toString().padStart(2, '0') } `;
  };

  const handleStop = () => {
    stopRecording();
    // Small delay to ensure blob is set in state (though the hook handles it via effect,
    // we might need to wait for the user to explicitly click 'Use Audio' or similar).
    // In this simplified flow, we'll let the user review before "submitting".
  };

  const handleSubmit = () => {
    if (audioBlob) {
      onAudioReady(audioBlob);
    }
  };

  return (
    <div className="flex flex-col items-center w-full p-6 bg-white rounded-2xl border border-slate-200 shadow-sm">
      <h3 className="text-lg font-semibold text-slate-700 mb-4">{label}</h3>

      {/* Timer / Visualizer Placeholder */}
      <div className={`relative flex items - center justify - center w - 32 h - 32 rounded - full mb - 6 transition - all duration - 300 ${ isRecording ? 'bg-red-50 ring-4 ring-red-100' : 'bg-slate-50' } `}>
        {isRecording && (
          <span className="absolute inline-flex h-full w-full rounded-full bg-red-400 opacity-20 animate-ping"></span>
        )}
        <div className="text-3xl font-mono font-medium text-slate-700">
          {formatTime(recordingTime)}
        </div>
      </div>

      {error && (
        <div className="text-red-500 text-sm mb-4 bg-red-50 px-3 py-1 rounded-md">
          {error}
        </div>
      )}

      {/* Controls */}
      <div className="flex items-center gap-4 mb-4">
        {!isRecording && !audioUrl && (
          <button
            onClick={startRecording}
            disabled={isProcessing}
            className="flex items-center justify-center w-14 h-14 rounded-full bg-indigo-600 hover:bg-indigo-700 text-white transition-colors shadow-lg shadow-indigo-200 disabled:opacity-50 disabled:cursor-not-allowed"
          >
            <Mic size={24} />
          </button>
        )}

        {isRecording && (
          <button
            onClick={handleStop}
            className="flex items-center justify-center w-14 h-14 rounded-full bg-red-500 hover:bg-red-600 text-white transition-colors shadow-lg shadow-red-200"
          >
            <Square size={24} fill="currentColor" />
          </button>
        )}

        {audioUrl && !isRecording && (
          <>
            <button
              onClick={() => {
                const audio = new Audio(audioUrl);
                audio.play();
              }}
              className="flex items-center justify-center w-12 h-12 rounded-full bg-slate-100 hover:bg-slate-200 text-slate-700 transition-colors"
            >
              <Play size={20} fill="currentColor" />
            </button>
            <button
              onClick={clearRecording}
              disabled={isProcessing}
              className="flex items-center justify-center w-12 h-12 rounded-full bg-slate-100 hover:bg-slate-200 text-slate-700 transition-colors disabled:opacity-50"
            >
              <Trash2 size={20} />
            </button>
          </>
        )}
      </div>

      {/* Action Button */}
      {audioUrl && !isRecording && (
        <button
          onClick={handleSubmit}
          disabled={isProcessing}
          className="w-full py-2.5 px-4 bg-indigo-600 hover:bg-indigo-700 text-white rounded-lg font-medium transition-colors flex items-center justify-center gap-2 disabled:opacity-70"
        >
          {isProcessing ? (
            <RefreshCw className="animate-spin" size={18} />
          ) : (
            'Process Audio'
          )}
        </button>
      )}

      {isRecording && <p className="text-sm text-slate-500 animate-pulse">Recording in progress...</p>}
      {!isRecording && !audioUrl && <p className="text-sm text-slate-400">Click microphone to start</p>}
    </div>
  );
};
