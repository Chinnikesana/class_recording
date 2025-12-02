import React from 'react';
import { TranscriptSegment } from '../types';
import { Download, FileText, User } from 'lucide-react';

interface ComparisonTranscriptViewProps {
    whisperSegments: TranscriptSegment[];
    gladiaSegments: TranscriptSegment[];
    isProcessingWhisper: boolean;
    isProcessingGladia: boolean;
}

// Helper to generate a consistent color for a speaker name
const getSpeakerColor = (name: string) => {
    const colors = [
        'text-blue-600 bg-blue-50 border-blue-100',
        'text-emerald-600 bg-emerald-50 border-emerald-100',
        'text-purple-600 bg-purple-50 border-purple-100',
        'text-orange-600 bg-orange-50 border-orange-100',
        'text-pink-600 bg-pink-50 border-pink-100',
    ];
    let hash = 0;
    for (let i = 0; i < name.length; i++) {
        hash = name.charCodeAt(i) + ((hash << 5) - hash);
    }
    const index = Math.abs(hash) % colors.length;
    return colors[index];
};

const TranscriptPane: React.FC<{
    title: string;
    segments: TranscriptSegment[];
    isProcessing: boolean;
    engineName: string;
}> = ({ title, segments, isProcessing, engineName }) => {
    const handleDownload = () => {
        const textContent = segments
            .map((s) => `[${s.start} - ${s.end}] ${s.speaker}: ${s.text}`)
            .join('\n');

        const blob = new Blob([textContent], { type: 'text/plain' });
        const url = URL.createObjectURL(blob);
        const a = document.createElement('a');
        a.href = url;
        a.download = `transcript_${engineName}_${new Date().toISOString().slice(0, 19)}.txt`;
        document.body.appendChild(a);
        a.click();
        document.body.removeChild(a);
        URL.revokeObjectURL(url);
    };

    const handleDownloadJSON = () => {
        const jsonContent = JSON.stringify(segments, null, 2);
        const blob = new Blob([jsonContent], { type: 'application/json' });
        const url = URL.createObjectURL(blob);
        const a = document.createElement('a');
        a.href = url;
        a.download = `transcript_${engineName}_${new Date().toISOString().slice(0, 19)}.json`;
        document.body.appendChild(a);
        a.click();
        document.body.removeChild(a);
        URL.revokeObjectURL(url);
    };

    if (isProcessing) {
        return (
            <div className="flex flex-col h-full border-2 border-dashed border-indigo-200 rounded-xl bg-indigo-50/30 p-6">
                <h3 className="text-lg font-semibold text-slate-800 mb-4">{title}</h3>
                <div className="flex-1 flex flex-col items-center justify-center">
                    <div className="animate-spin rounded-full h-12 w-12 border-b-2 border-indigo-600 mb-4"></div>
                    <p className="text-slate-600">Processing audio...</p>
                    <p className="text-sm text-slate-400 mt-1">This may take a minute</p>
                </div>
            </div>
        );
    }

    if (segments.length === 0) {
        return (
            <div className="flex flex-col h-full">
                <h3 className="text-lg font-semibold text-slate-800 mb-4">{title}</h3>
                <div className="flex-1 flex flex-col items-center justify-center border-2 border-dashed border-slate-200 rounded-xl bg-slate-50/50">
                    <FileText size={48} className="mb-4 opacity-50 text-slate-400" />
                    <p className="text-slate-400">Transcript will appear here after processing.</p>
                </div>
            </div>
        );
    }

    return (
        <div className="flex flex-col h-full">
            <div className="flex justify-between items-center mb-4">
                <h3 className="text-lg font-semibold text-slate-800">{title}</h3>
                <div className="flex gap-2">
                    <button
                        onClick={handleDownloadJSON}
                        className="flex items-center gap-1.5 px-3 py-1.5 text-xs font-medium text-slate-600 bg-white border border-slate-200 rounded-md hover:bg-slate-50 hover:text-indigo-600 transition-colors"
                    >
                        <code className="text-[10px]">JSON</code>
                    </button>
                    <button
                        onClick={handleDownload}
                        className="flex items-center gap-1.5 px-3 py-1.5 text-xs font-medium text-slate-600 bg-white border border-slate-200 rounded-md hover:bg-slate-50 hover:text-indigo-600 transition-colors"
                    >
                        <Download size={14} />
                        Text
                    </button>
                </div>
            </div>

            <div className="flex-1 overflow-y-auto max-h-[600px] space-y-4 pr-2 scrollbar-thin scrollbar-thumb-slate-200 scrollbar-track-transparent">
                {segments.map((segment, index) => {
                    const colorClass = getSpeakerColor(segment.speaker);
                    return (
                        <div key={index} className="flex flex-col gap-1">
                            <div className="flex items-baseline gap-2">
                                <span className={`px-2 py-0.5 rounded text-xs font-bold uppercase tracking-wider border ${colorClass} flex items-center gap-1`}>
                                    <User size={10} /> {segment.speaker}
                                </span>
                                <span className="text-xs font-mono text-slate-400">
                                    {segment.start} - {segment.end}
                                </span>
                            </div>
                            <p className="text-slate-700 leading-relaxed bg-white p-3 rounded-lg border border-slate-100 shadow-sm text-sm">
                                {segment.text}
                            </p>
                        </div>
                    );
                })}
            </div>
        </div>
    );
};

export const ComparisonTranscriptView: React.FC<ComparisonTranscriptViewProps> = ({
    whisperSegments,
    gladiaSegments,
    isProcessingWhisper,
    isProcessingGladia,
}) => {
    return (
        <div className="grid grid-cols-1 lg:grid-cols-2 gap-6 h-full">
            {/* Whisper Transcript Pane */}
            <div className="bg-white rounded-2xl shadow-sm border border-slate-200 p-6 flex flex-col min-h-[600px]">
                <TranscriptPane
                    title="Whisper Transcript"
                    segments={whisperSegments}
                    isProcessing={isProcessingWhisper}
                    engineName="whisper"
                />
            </div>

            {/* Gladia Transcript Pane */}
            <div className="bg-white rounded-2xl shadow-sm border border-slate-200 p-6 flex flex-col min-h-[600px]">
                <TranscriptPane
                    title="Gladia Transcript"
                    segments={gladiaSegments}
                    isProcessing={isProcessingGladia}
                    engineName="gladia"
                />
            </div>
        </div>
    );
};
