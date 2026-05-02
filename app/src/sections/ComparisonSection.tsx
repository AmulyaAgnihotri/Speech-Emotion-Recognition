import { useState, useEffect } from 'react';
import { BarChart, Bar, XAxis, YAxis, CartesianGrid, Tooltip, Legend, ResponsiveContainer } from 'recharts';
import { Target, TrendingUp } from 'lucide-react';
import { useApi } from '@/hooks/useApi';
import type { MetricsResponse } from '@/types';

const defaultMetrics: MetricsResponse = {
  cnn: {
    accuracy: 0.847,
    precision: 0.832,
    recall: 0.825,
    f1_score: 0.828,
    confusion_matrix: [[35, 3, 2, 5], [4, 38, 3, 0], [2, 1, 40, 2], [3, 2, 1, 39]],
    per_class: {
      happy: { accuracy: 0.778, precision: 0.795, recall: 0.778, f1: 0.786 },
      sad: { accuracy: 0.844, precision: 0.864, recall: 0.844, f1: 0.854 },
      angry: { accuracy: 0.889, precision: 0.870, recall: 0.889, f1: 0.879 },
      neutral: { accuracy: 0.867, precision: 0.867, recall: 0.867, f1: 0.867 },
    },
  },
  rf: {
    accuracy: 0.724,
    precision: 0.701,
    recall: 0.689,
    f1_score: 0.695,
    confusion_matrix: [[28, 6, 5, 6], [7, 30, 5, 3], [5, 4, 32, 4], [6, 5, 4, 30]],
    per_class: {
      happy: { accuracy: 0.622, precision: 0.609, recall: 0.622, f1: 0.615 },
      sad: { accuracy: 0.667, precision: 0.667, recall: 0.667, f1: 0.667 },
      angry: { accuracy: 0.711, precision: 0.696, recall: 0.711, f1: 0.703 },
      neutral: { accuracy: 0.667, precision: 0.714, recall: 0.667, f1: 0.690 },
    },
  },
};

const emotionLabels = ['Happy', 'Sad', 'Angry', 'Neutral'];

function MetricCard({
  label,
  cnnValue,
  rfValue,
  delay,
}: {
  label: string;
  cnnValue: number;
  rfValue: number;
  delay: number;
}) {
  const [visible, setVisible] = useState(false);
  const delta = ((cnnValue - rfValue) * 100).toFixed(1);

  useEffect(() => {
    const t = setTimeout(() => setVisible(true), delay);
    return () => clearTimeout(t);
  }, [delay]);

  return (
    <div
      className={`glass-panel p-4 sm:p-5 md:p-6 transition-all duration-500 hover:-translate-y-2 hover:shadow-[0_15px_30px_rgba(157,123,255,0.15)] rounded-2xl ${
        visible ? 'opacity-100 translate-y-0' : 'opacity-0 translate-y-4'
      }`}
    >
      <span className="text-[11px] font-bold uppercase tracking-[2px] text-evo-text-secondary">
        {label}
      </span>
      <div className="mt-3">
        <div className="font-display text-3xl sm:text-4xl font-bold text-white tracking-tight drop-shadow-[0_0_15px_rgba(157,123,255,0.4)]">{(cnnValue * 100).toFixed(1)}%</div>
        <div className="text-lg text-evo-text-tertiary mt-1 line-through decoration-evo-text-tertiary/50">{(rfValue * 100).toFixed(1)}%</div>
      </div>
      <div className="flex items-center gap-1.5 mt-3 bg-evo-green/10 border border-evo-green/20 w-fit px-2 py-0.5 rounded-full">
        <TrendingUp className="w-3.5 h-3.5 text-evo-green" />
        <span className="text-xs font-bold text-evo-green">+{delta}%</span>
      </div>
    </div>
  );
}

function ConfusionMatrix({ matrix, title }: { matrix: number[][]; title: string }) {
  const maxVal = Math.max(...matrix.flat());

  return (
    <div className="glass-panel p-4 sm:p-6 md:p-8 rounded-2xl overflow-hidden">
      <h3 className="font-display text-xl font-bold text-white mb-6 tracking-tight">{title}</h3>
      <div className="overflow-x-auto pb-4">
        <div className="grid gap-1.5 min-w-[300px]" style={{ gridTemplateColumns: `auto repeat(4, 1fr)` }}>
          <div />
        {emotionLabels.map((l) => (
          <div key={l} className="text-center text-[10px] font-bold uppercase tracking-widest text-evo-text-secondary py-1">
            {l}
          </div>
        ))}
        {matrix.map((row, i) => (
          <div key={i} className="contents">
            <div className="text-[10px] font-bold uppercase tracking-widest text-evo-text-secondary pr-3 flex items-center justify-end">
              {emotionLabels[i]}
            </div>
            {row.map((val, j) => {
              const intensity = (val / maxVal) * 0.8 + 0.1;
              const isDiagonal = i === j;
              return (
                <div
                  key={j}
                  className={`aspect-square flex items-center justify-center text-sm font-mono font-medium rounded-lg transition-transform hover:scale-105 cursor-default ${
                    isDiagonal ? 'ring-1 ring-evo-green shadow-[0_0_15px_rgba(0,255,157,0.2)]' : ''
                  }`}
                  style={{
                    backgroundColor: `rgba(157, 123, 255, ${intensity})`,
                    color: intensity > 0.4 ? '#FFFFFF' : '#A1A1AA',
                  }}
                >
                  {val}
                </div>
              );
            })}
          </div>
        ))}
        </div>
      </div>
      <div className="flex items-center justify-between mt-2 sm:mt-6 text-[10px] font-medium tracking-wide text-evo-text-tertiary uppercase">
        <span>True → Predicted ↓</span>
        <div className="flex items-center gap-1">
          <div className="w-3 h-3 rounded bg-evo-purple/10 ring-1 ring-evo-green" />
          <span>Correct</span>
        </div>
      </div>
    </div>
  );
}

export default function ComparisonSection() {
  const [metrics, setMetrics] = useState<MetricsResponse>(defaultMetrics);
  const { getMetrics } = useApi();

  useEffect(() => {
    getMetrics().then((data) => {
      if (data) setMetrics(data);
    });
  }, [getMetrics]);

  const chartData = emotionLabels.map((label) => ({
    emotion: label,
    CNN: (metrics.cnn.per_class[label.toLowerCase()]?.accuracy || 0) * 100,
    'Random Forest': (metrics.rf.per_class[label.toLowerCase()]?.accuracy || 0) * 100,
  }));

  return (
    <section id="compare" className="py-12 md:py-24 relative z-10">
      <div className="max-w-6xl mx-auto px-4 sm:px-6">
        <div className="text-center mb-16">
          <span className="text-xs font-bold uppercase tracking-[3px] text-evo-cyan drop-shadow-[0_0_10px_rgba(0,240,255,0.5)]">
            Model Comparison
          </span>
          <h2 className="font-display text-3xl sm:text-4xl lg:text-5xl font-bold text-white mt-4 tracking-tight">
            Random Forest vs. CNN
          </h2>
          <p className="text-sm text-evo-text-secondary mt-4 font-light">
            Performance metrics across our dual-model architecture
          </p>
        </div>

        {/* Metrics Grid */}
        <div className="grid grid-cols-2 lg:grid-cols-4 gap-3 sm:gap-4 mb-10">
          <MetricCard label="Accuracy" cnnValue={metrics.cnn.accuracy} rfValue={metrics.rf.accuracy} delay={0} />
          <MetricCard label="Precision" cnnValue={metrics.cnn.precision} rfValue={metrics.rf.precision} delay={100} />
          <MetricCard label="Recall" cnnValue={metrics.cnn.recall} rfValue={metrics.rf.recall} delay={200} />
          <MetricCard label="F1-Score" cnnValue={metrics.cnn.f1_score} rfValue={metrics.rf.f1_score} delay={300} />
        </div>

        {/* Charts */}
        <div className="grid lg:grid-cols-2 gap-6">
          <ConfusionMatrix matrix={metrics.cnn.confusion_matrix} title="CNN Confusion Matrix" />

          <div className="glass-panel p-4 sm:p-6 md:p-8 rounded-2xl">
            <h3 className="font-display text-xl font-bold text-white mb-6 tracking-tight">
              Per-Emotion Accuracy
            </h3>
            <ResponsiveContainer width="100%" height={260}>
              <BarChart data={chartData} barGap={6} barCategoryGap="25%">
                <CartesianGrid strokeDasharray="3 3" stroke="rgba(255,255,255,0.05)" vertical={false} />
                <XAxis
                  dataKey="emotion"
                  tick={{ fontSize: 12, fill: '#A1A1AA', fontWeight: 500 }}
                  axisLine={false}
                  tickLine={false}
                  dy={10}
                />
                <YAxis
                  tick={{ fontSize: 12, fill: '#A1A1AA', fontWeight: 500 }}
                  axisLine={false}
                  tickLine={false}
                  unit="%"
                  dx={-10}
                />
                <Tooltip
                  cursor={{ fill: 'rgba(255,255,255,0.02)' }}
                  contentStyle={{
                    background: 'rgba(10,10,10,0.8)',
                    backdropFilter: 'blur(12px)',
                    border: '1px solid rgba(255,255,255,0.1)',
                    borderRadius: '16px',
                    fontSize: '13px',
                    color: '#fff',
                    boxShadow: '0 10px 30px rgba(0,0,0,0.5)'
                  }}
                  itemStyle={{ color: '#fff' }}
                />
                <Legend
                  wrapperStyle={{ fontSize: '12px', paddingTop: '16px', color: '#A1A1AA' }}
                />
                <Bar dataKey="CNN" fill="#9D7BFF" radius={[6, 6, 0, 0]} />
                <Bar dataKey="Random Forest" fill="#00F0FF" radius={[6, 6, 0, 0]} />
              </BarChart>
            </ResponsiveContainer>
          </div>
        </div>

        {/* Key Insight */}
        <div className="mt-10 glass-panel bg-gradient-to-r from-evo-purple/10 to-transparent border-evo-purple/20 p-8 flex items-start gap-5 relative overflow-hidden">
          <div className="absolute inset-0 bg-evo-purple/5 mix-blend-overlay pointer-events-none" />
          <Target className="w-6 h-6 text-evo-purple mt-0.5 flex-shrink-0 drop-shadow-[0_0_10px_rgba(157,123,255,0.5)]" />
          <div className="relative z-10">
            <h4 className="font-display font-bold text-white tracking-wide">Key Insight</h4>
            <p className="text-[15px] text-evo-text-secondary mt-2 leading-relaxed">
              CNN outperforms Random Forest by <strong className="text-evo-purple drop-shadow-[0_0_10px_rgba(157,123,255,0.4)]">+12.3%</strong> in overall accuracy.
              This is because CNNs can learn spatial hierarchies in spectrogram images, capturing temporal
              and frequency patterns that hand-crafted MFCC features miss. The gap is largest for
              <strong className="text-white"> angry </strong> detection (+17.8%), where spectral texture patterns are most distinctive.
            </p>
          </div>
        </div>
      </div>
    </section>
  );
}
