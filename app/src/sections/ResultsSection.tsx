import { useState, useEffect, useRef } from 'react';
import { Smile, Frown, Flame, Meh, TrendingUp, Loader2 } from 'lucide-react';
import type { PredictionResponse } from '@/types';
import { EMOTION_COLORS, EMOTION_LABELS } from '@/types';

interface ResultsSectionProps {
  prediction: PredictionResponse | null;
  isAnalyzing: boolean;
}

const emotionIcons: Record<string, React.ReactNode> = {
  happy: <Smile className="w-10 h-10 md:w-12 md:h-12" />,
  sad: <Frown className="w-10 h-10 md:w-12 md:h-12" />,
  angry: <Flame className="w-10 h-10 md:w-12 md:h-12" />,
  neutral: <Meh className="w-10 h-10 md:w-12 md:h-12" />,
};

function ConfidenceBars({ probabilities }: { probabilities: Record<string, number> }) {
  const sorted = Object.entries(probabilities).sort((a, b) => b[1] - a[1]);
  const barsRef = useRef<HTMLDivElement[]>([]);

  useEffect(() => {
    barsRef.current.forEach((bar, i) => {
      if (bar) {
        setTimeout(() => {
          bar.style.width = `${sorted[i][1] * 100}%`;
        }, i * 100);
      }
    });
  }, [sorted]);

  return (
    <div className="space-y-3">
      {sorted.map(([emotion, prob]) => (
        <div key={emotion} className="flex items-center gap-3">
          <span className="text-sm text-evo-text-secondary w-16 capitalize">{EMOTION_LABELS[emotion]}</span>
          <div className="flex-1 h-8 bg-evo-bg rounded-full overflow-hidden">
            <div
              ref={(el) => { if (el) barsRef.current[sorted.findIndex(([e]) => e === emotion)] = el; }}
              className="h-full rounded-full transition-all duration-1000 ease-out flex items-center justify-end pr-2 relative overflow-hidden"
              style={{
                width: '0%',
                backgroundColor: EMOTION_COLORS[emotion] + '20',
                boxShadow: `inset 0 0 10px ${EMOTION_COLORS[emotion]}10`
              }}
            >
              <div
                className="h-full rounded-full absolute left-0 transition-all duration-1000 ease-out"
                style={{
                  width: `${prob * 100}%`,
                  backgroundColor: EMOTION_COLORS[emotion],
                  boxShadow: `0 0 15px ${EMOTION_COLORS[emotion]}`,
                  opacity: 0.9,
                }}
              />
            </div>
          </div>
          <span className="text-sm font-mono text-evo-text-secondary w-12 text-right">
            {(prob * 100).toFixed(0)}%
          </span>
        </div>
      ))}
    </div>
  );
}

function EmotionResult({
  title,
  badge,
  badgeColor,
  prediction,
  delay,
}: {
  title: string;
  badge: string;
  badgeColor: string;
  prediction: PredictionResponse['cnn_prediction'];
  delay: number;
}) {
  const [visible, setVisible] = useState(false);

  useEffect(() => {
    const timer = setTimeout(() => setVisible(true), delay);
    return () => clearTimeout(timer);
  }, [delay]);

  const emotion = prediction.emotion;
  const color = EMOTION_COLORS[emotion] || '#A0A0A0';

  return (
    <div
      className={`glass-panel rounded-2xl p-6 md:p-8 transition-all duration-700 hover:-translate-y-2 hover:shadow-[0_20px_40px_rgba(0,0,0,0.4)] ${
        visible ? 'opacity-100 translate-y-0' : 'opacity-0 translate-y-6'
      }`}
      style={{
        boxShadow: visible ? `0 0 30px ${color}15` : 'none',
        borderColor: `${color}30`
      }}
    >
      <div className="flex items-center justify-between mb-8">
        <h3 className="font-display text-xl sm:text-2xl font-bold text-white">{title}</h3>
        <span
          className="px-3 py-1 text-[10px] font-semibold uppercase tracking-wider text-white rounded-full"
          style={{ backgroundColor: badgeColor }}
        >
          {badge}
        </span>
      </div>

      <div className="text-center mb-6">
        <div
          className="inline-flex items-center justify-center w-20 h-20 md:w-28 md:h-28 rounded-full mb-4 transition-transform duration-500 hover:scale-110"
          style={{ 
            backgroundColor: color + '15', 
            color,
            boxShadow: `0 0 40px ${color}20` 
          }}
        >
          <div className="transform scale-125 drop-shadow-[0_0_10px_currentColor]">{emotionIcons[emotion]}</div>
        </div>
        <div className="font-display text-3xl md:text-4xl font-bold capitalize tracking-tight" style={{ color, textShadow: `0 0 20px ${color}40` }}>
          {EMOTION_LABELS[emotion]}
        </div>
        <div className="text-sm font-medium text-evo-text-secondary mt-2 tracking-wide uppercase">
          {(prediction.confidence * 100).toFixed(0)}% confident
        </div>
      </div>

      <ConfidenceBars probabilities={prediction.all_probabilities} />
    </div>
  );
}

export default function ResultsSection({ prediction, isAnalyzing }: ResultsSectionProps) {
  if (isAnalyzing) {
    return (
      <section className="py-12 md:py-20 relative z-10">
        <div className="max-w-4xl mx-auto px-6 text-center">
          <div className="glass-panel rounded-3xl p-8 md:p-16 animate-pulse">
            <div className="relative w-16 h-16 mx-auto mb-6">
              <div className="absolute inset-0 border-4 border-evo-purple/30 rounded-full"></div>
              <div className="absolute inset-0 border-4 border-evo-purple rounded-full border-t-transparent animate-spin"></div>
              <Loader2 className="w-8 h-8 text-evo-purple absolute top-1/2 left-1/2 -translate-x-1/2 -translate-y-1/2 animate-pulse" />
            </div>
            <h3 className="font-display text-2xl font-bold text-white">Processing Audio...</h3>
            <p className="text-sm text-evo-text-secondary mt-3 font-light">
              Running dual-model inference (RF + CNN)
            </p>
          </div>
        </div>
      </section>
    );
  }

  if (!prediction) {
    return (
      <section className="py-12 md:py-20 relative z-10">
        <div className="max-w-4xl mx-auto px-6 text-center">
          <div className="glass-panel bg-white/5 border-dashed border-white/20 rounded-3xl p-8 md:p-16 opacity-70">
            <TrendingUp className="w-12 h-12 text-evo-text-tertiary mx-auto mb-4 opacity-50" />
            <h3 className="font-display text-lg sm:text-xl font-medium text-evo-text-secondary">
              Upload or record audio to see emotion predictions
            </h3>
          </div>
        </div>
      </section>
    );
  }

  return (
    <section className="py-12 md:py-20 relative z-10">
      <div className="max-w-5xl mx-auto px-4 sm:px-6">
        <div className="text-center mb-16">
          <span className="text-xs font-bold uppercase tracking-[3px] text-evo-purple drop-shadow-[0_0_10px_rgba(157,123,255,0.5)]">
            Analysis Results
          </span>
          <h2 className="font-display text-3xl sm:text-4xl lg:text-5xl font-bold text-white mt-4 tracking-tight">
            Detected Emotion
          </h2>
        </div>

        <div className="glass-panel rounded-3xl p-8 md:p-10 mb-8 border border-evo-purple/20 bg-gradient-to-br from-evo-purple/12 to-transparent">
          <div className="flex flex-col md:flex-row md:items-center md:justify-between gap-6">
            <div>
              <span className="inline-flex px-3 py-1 rounded-full bg-evo-purple/20 text-evo-purple text-[10px] font-semibold uppercase tracking-[2px]">
                Final Ensemble Result
              </span>
              <div className="mt-4 flex items-center gap-4">
                <div
                  className="inline-flex items-center justify-center w-16 h-16 rounded-full"
                  style={{
                    backgroundColor: `${EMOTION_COLORS[prediction.ensemble_prediction.emotion] || '#A0A0A0'}20`,
                    color: EMOTION_COLORS[prediction.ensemble_prediction.emotion] || '#A0A0A0',
                  }}
                >
                  {emotionIcons[prediction.ensemble_prediction.emotion]}
                </div>
                <div>
                  <div
                    className="font-display text-3xl md:text-4xl font-bold tracking-tight"
                    style={{ color: EMOTION_COLORS[prediction.ensemble_prediction.emotion] || '#A0A0A0' }}
                  >
                    {EMOTION_LABELS[prediction.ensemble_prediction.emotion]}
                  </div>
                  <p className="text-sm text-evo-text-secondary mt-1">
                    {(prediction.ensemble_prediction.confidence * 100).toFixed(0)}% confidence
                  </p>
                </div>
              </div>
            </div>

            <div className="min-w-[220px]">
              <p className="text-xs uppercase tracking-[2px] text-evo-text-tertiary mb-3">
                Model Agreement
              </p>
              <div className="rounded-2xl border border-white/10 bg-black/25 px-4 py-4">
                <p className="text-white font-medium">
                  {prediction.ensemble_prediction.models_agree ? 'CNN and RF agree' : 'CNN and RF disagree'}
                </p>
                <p className="text-sm text-evo-text-secondary mt-1">
                  CNN: {EMOTION_LABELS[prediction.cnn_prediction.emotion]} | RF: {EMOTION_LABELS[prediction.rf_prediction.emotion]}
                </p>
              </div>
            </div>
          </div>
        </div>

        <div className="grid md:grid-cols-2 gap-6">
          <EmotionResult
            title="CNN Prediction"
            badge="Model A"
            badgeColor="#7B4DFF"
            prediction={prediction.cnn_prediction}
            delay={100}
          />
          <EmotionResult
            title="Random Forest"
            badge="Model B"
            badgeColor="#00B8D9"
            prediction={prediction.rf_prediction}
            delay={300}
          />
        </div>

        {prediction.processing_time_ms > 0 && (
          <p className="text-center text-xs text-evo-text-tertiary mt-4">
            Processed in {prediction.processing_time_ms}ms
          </p>
        )}
      </div>
    </section>
  );
}
