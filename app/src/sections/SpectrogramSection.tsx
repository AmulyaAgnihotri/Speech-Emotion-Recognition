import { ImageOff } from 'lucide-react';
import type { PredictionResponse } from '@/types';

interface SpectrogramSectionProps {
  prediction: PredictionResponse | null;
}

export default function SpectrogramSection({ prediction }: SpectrogramSectionProps) {
  const spectrogramSrc = prediction?.spectrogram ? `data:image/png;base64,${prediction.spectrogram}` : null;

  return (
    <section className="py-20 relative z-10">
      <div className="max-w-4xl mx-auto px-6">
        <div className="text-center mb-16">
          <span className="text-xs font-bold uppercase tracking-[3px] text-evo-cyan drop-shadow-[0_0_10px_rgba(0,240,255,0.5)]">
            Spectrogram Analysis
          </span>
          <h2 className="font-display text-4xl lg:text-5xl font-bold text-white mt-4 tracking-tight">
            See the Sound
          </h2>
          <p className="text-sm text-evo-text-secondary mt-4 font-light">
            Mel spectrogram visualization showing how CNN processes audio as images
          </p>
        </div>

        <div className="glass-panel rounded-3xl overflow-hidden border-evo-purple/30 shadow-[0_0_40px_rgba(157,123,255,0.1)]">
          {spectrogramSrc ? (
            <>
              <img
                src={spectrogramSrc}
                alt="Mel Spectrogram"
                className="w-full h-80 object-contain drop-shadow-[0_0_20px_rgba(157,123,255,0.3)]"
              />
              <div className="px-6 py-4 flex items-center justify-between bg-black/40 border-t border-white/10 backdrop-blur-md">
                <span className="text-[10px] font-mono text-white/60 tracking-wider">Time →</span>
                <div className="flex items-center gap-3">
                  <span className="text-[10px] font-mono text-white/60 tracking-wider">Low Energy</span>
                  <div
                    className="w-32 h-2 rounded-full"
                    style={{
                      background: 'linear-gradient(90deg, #440154, #31688E, #35B779, #FDE725)',
                    }}
                  />
                  <span className="text-[10px] font-mono text-white/60 tracking-wider">High Energy</span>
                </div>
                <span className="text-[10px] font-mono text-white/60 tracking-wider">↑ Frequency</span>
              </div>
            </>
          ) : (
            <div className="h-80 flex flex-col items-center justify-center text-white/30 bg-black/20">
              <ImageOff className="w-12 h-12 mb-4 drop-shadow-[0_0_10px_rgba(255,255,255,0.2)]" />
              <p className="text-sm tracking-wide">Upload audio to generate spectrogram</p>
            </div>
          )}
        </div>

        {/* Waveform */}
        {prediction?.waveform && (
          <div className="mt-10">
            <h4 className="text-[11px] font-bold uppercase tracking-[2px] text-evo-cyan mb-4 drop-shadow-[0_0_10px_rgba(0,240,255,0.3)]">
              Waveform
            </h4>
            <div className="glass-panel rounded-2xl overflow-hidden border-evo-cyan/30 shadow-[0_0_30px_rgba(0,240,255,0.1)] p-4 bg-black/40">
              <img
                src={`data:image/png;base64,${prediction.waveform}`}
                alt="Audio Waveform"
                className="w-full h-24 object-contain opacity-90 drop-shadow-[0_0_10px_rgba(0,240,255,0.3)] filter brightness-150 contrast-125 hue-rotate-180"
              />
            </div>
          </div>
        )}
      </div>
    </section>
  );
}
