import { useState, useRef, useCallback } from 'react';
import { Upload, Mic, Play, Pause, Loader2, X, FileAudio } from 'lucide-react';
import { useApi } from '@/hooks/useApi';
import { useAudioRecorder } from '@/hooks/useAudioRecorder';
import type { PredictionResponse } from '@/types';

// Helper function to convert any audio file to WAV
async function convertToWav(file: File): Promise<File> {
  const arrayBuffer = await file.arrayBuffer();
  // @ts-expect-error: webkitAudioContext fallback for older Safari
  const audioContext = new (window.AudioContext || window.webkitAudioContext)();
  
  const audioBuffer = await new Promise<AudioBuffer>((resolve, reject) => {
    const decodeResult = audioContext.decodeAudioData(
      arrayBuffer,
      (buffer) => resolve(buffer),
      (err) => reject(err)
    );
    if (decodeResult instanceof Promise) {
      decodeResult.then(resolve).catch(reject);
    }
  });

  if (!audioBuffer) throw new Error("Decoded audio buffer is empty");
  
  const numChannels = audioBuffer.numberOfChannels;
  const sampleRate = audioBuffer.sampleRate;
  const format = 1; // PCM
  const bitDepth = 16;
  
  let result: Float32Array;
  if (numChannels === 2) {
    const left = audioBuffer.getChannelData(0);
    const right = audioBuffer.getChannelData(1);
    result = new Float32Array(left.length + right.length);
    for (let i = 0; i < left.length; i++) {
      result[i * 2] = left[i];
      result[i * 2 + 1] = right[i];
    }
  } else {
    result = audioBuffer.getChannelData(0);
  }

  const dataLength = result.length * (bitDepth / 8);
  const bufferLength = 44 + dataLength;
  const wavBuffer = new ArrayBuffer(bufferLength);
  const view = new DataView(wavBuffer);

  const writeString = (view: DataView, offset: number, string: string) => {
    for (let i = 0; i < string.length; i++) {
      view.setUint8(offset + i, string.charCodeAt(i));
    }
  };

  writeString(view, 0, 'RIFF');
  view.setUint32(4, 36 + dataLength, true);
  writeString(view, 8, 'WAVE');
  writeString(view, 12, 'fmt ');
  view.setUint32(16, 16, true);
  view.setUint16(20, format, true);
  view.setUint16(22, numChannels, true);
  view.setUint32(24, sampleRate, true);
  view.setUint32(28, sampleRate * numChannels * (bitDepth / 8), true);
  view.setUint16(32, numChannels * (bitDepth / 8), true);
  view.setUint16(34, bitDepth, true);
  writeString(view, 36, 'data');
  view.setUint32(40, dataLength, true);

  let offset = 44;
  for (let i = 0; i < result.length; i++, offset += 2) {
    const sample = Math.max(-1, Math.min(1, result[i]));
    view.setInt16(offset, sample < 0 ? sample * 0x8000 : sample * 0x7FFF, true);
  }

  const blob = new Blob([view], { type: 'audio/wav' });
  const originalName = file.name.split('.').slice(0, -1).join('.') || 'audio';
  return new File([blob], `${originalName}.wav`, { type: 'audio/wav' });
}

interface AudioInputSectionProps {
  onPrediction: (result: PredictionResponse) => void;
  onAnalyzing: () => void;
  onAnalysisComplete: () => void;
  isAnalyzing: boolean;
}

export default function AudioInputSection({
  onPrediction,
  onAnalyzing,
  onAnalysisComplete,
  isAnalyzing,
}: AudioInputSectionProps) {
  const [dragActive, setDragActive] = useState(false);
  const [uploadedFile, setUploadedFile] = useState<File | null>(null);
  const [isPlaying, setIsPlaying] = useState(false);
  const audioRef = useRef<HTMLAudioElement | null>(null);
  const fileInputRef = useRef<HTMLInputElement>(null);

  const { predictFile, predictLive, error } = useApi();
  const { isRecording, recordingTime, audioUrl, startRecording, stopRecording, clearRecording, blobToBase64 } =
    useAudioRecorder(30000);

  const handleDrag = useCallback((e: React.DragEvent) => {
    e.preventDefault();
    e.stopPropagation();
    if (e.type === 'dragenter' || e.type === 'dragover') setDragActive(true);
    else if (e.type === 'dragleave') setDragActive(false);
  }, []);

  const handleDrop = useCallback(
    async (e: React.DragEvent) => {
      e.preventDefault();
      e.stopPropagation();
      setDragActive(false);
      if (e.dataTransfer.files?.[0]) {
        try {
          const wavFile = await convertToWav(e.dataTransfer.files[0]);
          setUploadedFile(wavFile);
          clearRecording();
        } catch (err) {
          console.error("Failed to convert uploaded file to WAV", err);
          // Fallback to original
          setUploadedFile(e.dataTransfer.files[0]);
          clearRecording();
        }
      }
    },
    [clearRecording]
  );

  const handleFileSelect = useCallback(
    async (e: React.ChangeEvent<HTMLInputElement>) => {
      if (e.target.files?.[0]) {
        try {
          const wavFile = await convertToWav(e.target.files[0]);
          setUploadedFile(wavFile);
          clearRecording();
        } catch (err) {
          console.error("Failed to convert uploaded file to WAV", err);
          // Fallback to original
          setUploadedFile(e.target.files[0]);
          clearRecording();
        }
      }
    },
    [clearRecording]
  );

  const handleAnalyze = useCallback(async () => {
    onAnalyzing();

    let result: PredictionResponse | null = null;

    if (uploadedFile) {
      result = await predictFile(uploadedFile);
    } else if (audioUrl) {
      const base64 = await blobToBase64();
      result = await predictLive(base64);
    }

    if (result) {
      onPrediction(result);
      return;
    }

    onAnalysisComplete();
  }, [
    uploadedFile,
    audioUrl,
    onAnalyzing,
    predictFile,
    predictLive,
    blobToBase64,
    onPrediction,
    onAnalysisComplete,
  ]);

  const clearAll = useCallback(() => {
    setUploadedFile(null);
    clearRecording();
    if (audioRef.current) {
      audioRef.current.pause();
      setIsPlaying(false);
    }
  }, [clearRecording]);

  const formatTime = (ms: number) => {
    const s = Math.floor(ms / 1000);
    return `${String(s).padStart(2, '0')}:${String(Math.floor((ms % 1000) / 10)).padStart(2, '0')}`;
  };

  const hasAudio = uploadedFile || audioUrl;

  return (
    <section id="analyze" className="py-12 md:py-20 relative z-10">
      <div className="max-w-4xl mx-auto px-4 sm:px-6">
        <div className="glass-panel p-6 sm:p-8 md:p-12 rounded-3xl relative overflow-hidden">
          {/* Subtle gradient background for the panel */}
          <div className="absolute inset-0 bg-gradient-to-br from-white/5 to-transparent pointer-events-none" />

          <div className="text-center mb-10 relative z-10">
            <h2 className="font-display text-3xl sm:text-4xl font-bold text-white tracking-tight">
              Audio Input
            </h2>
            <p className="text-evo-text-secondary mt-3 text-sm font-light">
              Upload a file or record live audio for emotion analysis
            </p>
          </div>

          {!hasAudio && (
            <div className="grid md:grid-cols-2 gap-4 sm:gap-6">
              <div
                className={`relative group border border-white/10 rounded-2xl p-6 sm:p-10 text-center cursor-pointer transition-all duration-300 backdrop-blur-md overflow-hidden ${
                  dragActive
                    ? 'border-evo-purple bg-evo-purple/10 shadow-[0_0_30px_rgba(157,123,255,0.2)]'
                    : 'bg-white/5 hover:bg-white/10 hover:border-evo-purple/50'
                }`}
                onDragEnter={handleDrag}
                onDragLeave={handleDrag}
                onDragOver={handleDrag}
                onDrop={handleDrop}
                onClick={() => fileInputRef.current?.click()}
              >
                {/* Glow effect on hover */}
                <div className="absolute inset-0 bg-gradient-to-t from-evo-purple/10 to-transparent opacity-0 group-hover:opacity-100 transition-opacity duration-500 pointer-events-none" />
                
                <input
                  ref={fileInputRef}
                  type="file"
                  accept="audio/*"
                  className="hidden"
                  onChange={handleFileSelect}
                />
                <Upload className="w-12 h-12 text-evo-purple mx-auto mb-4 group-hover:-translate-y-1 transition-transform duration-300" />
                <h3 className="font-display text-lg font-semibold text-white mb-1">
                  Drop Audio File
                </h3>
                <p className="text-xs text-evo-text-tertiary uppercase tracking-wider">
                  WAV, MP3, or M4A (max 10MB)
                </p>
                <div className="flex gap-2 justify-center mt-6">
                  {['WAV', 'MP3', 'M4A'].map((fmt) => (
                    <span
                      key={fmt}
                      className="px-3 py-1 text-[10px] font-medium uppercase tracking-wider bg-black/40 text-evo-text-secondary rounded-full border border-white/5"
                    >
                      {fmt}
                    </span>
                  ))}
                </div>
              </div>

              {/* Record Card */}
              <div className="relative group border border-white/10 bg-white/5 rounded-2xl p-10 text-center transition-all duration-300 backdrop-blur-md hover:bg-white/10 hover:border-evo-cyan/50 hover:shadow-[0_0_20px_rgba(0,240,255,0.1)] overflow-hidden">
                <div className="absolute inset-0 bg-gradient-to-t from-evo-cyan/10 to-transparent opacity-0 group-hover:opacity-100 transition-opacity duration-500 pointer-events-none" />
                
                <button
                  onClick={isRecording ? stopRecording : startRecording}
                  className={`w-16 h-16 rounded-full flex items-center justify-center mx-auto mb-5 transition-all duration-300 relative z-10 ${
                    isRecording
                      ? 'bg-evo-coral shadow-[0_0_30px_rgba(255,77,77,0.5)] animate-record-pulse scale-110'
                      : 'bg-evo-cyan hover:shadow-[0_0_20px_rgba(0,240,255,0.4)] group-hover:scale-105'
                  }`}
                >
                  {isRecording ? (
                    <span className="text-white font-mono text-sm tracking-wider">{formatTime(recordingTime)}</span>
                  ) : (
                    <Mic className="w-6 h-6 text-[#0A0A0A]" />
                  )}
                </button>
                <h3 className="font-display text-lg font-semibold text-white mb-1 relative z-10">
                  {isRecording ? 'Recording...' : 'Record Live'}
                </h3>
                <p className="text-xs text-evo-text-tertiary uppercase tracking-wider relative z-10">
                  Up to 30 seconds of speech
                </p>
              </div>
            </div>
          )}

          {/* Audio Preview */}
          {hasAudio && (
            <div className="mt-8 bg-black/30 border border-white/5 rounded-2xl p-6 backdrop-blur-md relative z-10">
              <div className="flex items-center justify-between mb-6">
                <div className="flex items-center gap-4">
                  <div className="p-3 bg-evo-purple/20 rounded-xl">
                    <FileAudio className="w-6 h-6 text-evo-purple" />
                  </div>
                  <span className="text-sm font-medium text-white truncate max-w-[200px] md:max-w-xs">
                    {uploadedFile?.name || 'Recorded Audio'}
                  </span>
                </div>
                <button onClick={clearAll} className="p-2 hover:bg-white/10 rounded-xl transition-colors">
                  <X className="w-4 h-4 text-evo-text-tertiary hover:text-white" />
                </button>
              </div>

              {audioUrl && (
                <div className="flex items-center gap-3 mb-4">
                  <button
                    onClick={() => {
                      if (audioRef.current) {
                        if (isPlaying) {
                          audioRef.current.pause();
                        } else {
                          audioRef.current.play();
                        }
                        setIsPlaying(!isPlaying);
                      }
                    }}
                    className="w-10 h-10 rounded-full bg-evo-purple text-white flex items-center justify-center hover:opacity-90"
                  >
                    {isPlaying ? <Pause className="w-4 h-4" /> : <Play className="w-4 h-4 ml-0.5" />}
                  </button>
                  <audio
                    ref={audioRef}
                    src={audioUrl}
                    onEnded={() => setIsPlaying(false)}
                    className="hidden"
                  />
                </div>
              )}

              <button
                onClick={handleAnalyze}
                disabled={isAnalyzing}
                className="glass-button w-full py-4 bg-evo-purple text-white font-medium text-sm rounded-xl transition-all disabled:opacity-50 disabled:cursor-not-allowed flex items-center justify-center gap-2"
              >
                {isAnalyzing ? (
                  <>
                    <Loader2 className="w-5 h-5 animate-spin" />
                    Processing with Dual Models...
                  </>
                ) : (
                  'Analyze Emotion'
                )}
              </button>

              {error && (
                <div className="mt-4 rounded-xl border border-amber-400/20 bg-amber-400/10 px-4 py-3 text-left">
                  <p className="text-sm text-amber-100">{error}</p>
                </div>
              )}
            </div>
          )}
        </div>
      </div>
    </section>
  );
}
