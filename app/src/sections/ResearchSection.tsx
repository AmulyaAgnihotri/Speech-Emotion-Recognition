import { useState } from 'react';
import { ChevronDown, BookOpen, Mic, Cpu, Database, ArrowRight } from 'lucide-react';

interface AccordionItemProps {
  title: string;
  content: string;
  icon: React.ReactNode;
  isOpen: boolean;
  onClick: () => void;
}

function AccordionItem({ title, content, icon, isOpen, onClick }: AccordionItemProps) {
  return (
    <div className="glass-panel overflow-hidden transition-all duration-300 hover:shadow-[0_10px_30px_rgba(157,123,255,0.1)] rounded-xl border border-white/10">
      <button
        onClick={onClick}
        className="w-full flex items-center justify-between p-4 sm:p-6 text-left"
      >
        <div className="flex items-center gap-3">
          <div className="w-10 h-10 rounded-lg bg-evo-purple/20 flex items-center justify-center text-evo-purple drop-shadow-[0_0_10px_rgba(157,123,255,0.3)]">
            {icon}
          </div>
          <span className="font-display font-semibold text-white tracking-wide">{title}</span>
        </div>
        <ChevronDown
          className={`w-5 h-5 text-evo-text-tertiary transition-transform duration-300 ${
            isOpen ? 'rotate-180' : ''
          }`}
        />
      </button>
      <div
        className={`overflow-hidden transition-all duration-300 ${
          isOpen ? 'max-h-96 opacity-100' : 'max-h-0 opacity-0'
        }`}
      >
        <div className="px-4 sm:px-6 pb-4 sm:pb-6 pt-0">
          <div className="border-t border-white/10 pt-4 sm:pt-5">
            <p className="text-sm text-evo-text-secondary leading-relaxed font-light">{content}</p>
          </div>
        </div>
      </div>
    </div>
  );
}

const researchItems = [
  {
    title: 'Why MFCC Features?',
    icon: <BookOpen className="w-5 h-5" />,
    content:
      'MFCC (Mel-Frequency Cepstral Coefficients) capture the spectral envelope of speech by modeling human auditory perception. We extract 40 MFCC features plus chroma and spectral contrast to represent timbral characteristics. The Random Forest classifier uses these 130-dimensional feature vectors to distinguish emotional states based on pitch, formants, and energy distribution. MFCCs are effective because they compress the spectral information into a compact representation that mimics how the human ear perceives sound.',
  },
  {
    title: 'Why CNN with Spectrograms?',
    icon: <Cpu className="w-5 h-5" />,
    content:
      'CNNs excel at spatial pattern recognition. By converting audio into 128x128 mel spectrograms — 2D time-frequency images — we leverage Conv2D layers to learn hierarchical features: low-level (edges, textures) to high-level (phoneme patterns, prosodic contours). Our architecture uses 4 Conv2D blocks with BatchNorm, MaxPooling and Dropout, achieving 84.7% accuracy vs 72.4% for Random Forest. The key advantage is that CNNs learn features directly from raw spectral data rather than relying on hand-crafted features.',
  },
  {
    title: 'Emotion Overlap & Dataset Challenges',
    icon: <Database className="w-5 h-5" />,
    content:
      'Sad and neutral emotions often overlap in acoustic features — both exhibit low pitch variation and energy. Happy and angry share high intensity but differ in spectral tilt. The RAVDESS dataset provides 1,440 utterances from 24 actors, but limited speaker diversity can cause overfitting. We apply data augmentation (noise injection, pitch shifting, time stretching) to improve generalization. Cross-language emotion detection remains a challenge due to prosodic differences across languages.',
  },
  {
    title: 'Future: Transformers & Multimodal Approaches',
    icon: <Mic className="w-5 h-5" />,
    content:
      'Wav2Vec 2.0 and HuBERT use transformer self-attention to learn representations directly from raw audio, achieving state-of-the-art SER results. LSTM networks model temporal dependencies in sequential audio features. Multimodal fusion combining audio spectrograms with facial expression landmarks provides richer emotional context and improved robustness. The future direction is end-to-end learning with minimal preprocessing, allowing models to discover optimal representations directly from raw waveforms.',
  },
];

const pipelineSteps = [
  { label: 'Audio Input', icon: <Mic className="w-4 h-4" /> },
  { label: 'Preprocessing', icon: <BookOpen className="w-4 h-4" /> },
  { label: 'Feature Extraction', icon: <Cpu className="w-4 h-4" /> },
  { label: 'Model Inference', icon: <Database className="w-4 h-4" /> },
  { label: 'Emotion Output', icon: <ArrowRight className="w-4 h-4" /> },
];

export default function ResearchSection() {
  const [openIndex, setOpenIndex] = useState<number | null>(0);

  return (
    <section id="research" className="py-12 md:py-24 relative z-10">
      <div className="max-w-4xl mx-auto px-4 sm:px-6">
        <div className="text-center mb-16">
          <span className="text-xs font-bold uppercase tracking-[3px] text-evo-purple drop-shadow-[0_0_10px_rgba(157,123,255,0.5)]">
            Research & Methodology
          </span>
          <h2 className="font-display text-3xl sm:text-4xl lg:text-5xl font-bold text-white mt-4 tracking-tight">
            How It Works
          </h2>
          <p className="text-sm text-evo-text-secondary mt-4 font-light">
            Understanding the science behind EmoVoice AI
          </p>
        </div>

        {/* Accordion */}
        <div className="space-y-3">
          {researchItems.map((item, i) => (
            <AccordionItem
              key={i}
              title={item.title}
              content={item.content}
              icon={item.icon}
              isOpen={openIndex === i}
              onClick={() => setOpenIndex(openIndex === i ? null : i)}
            />
          ))}
        </div>

        {/* Pipeline Diagram */}
        <div className="mt-16">
          <h3 className="font-display text-xl font-bold text-white mb-8 text-center tracking-wide">
            Processing Pipeline
          </h3>
          <div className="flex flex-wrap items-center justify-center gap-3">
            {pipelineSteps.map((step, i) => (
              <div key={i} className="flex items-center gap-2 sm:gap-3">
                <div className="flex flex-col items-center">
                  <div className="px-4 sm:px-6 py-3 sm:py-4 glass-panel border border-white/10 rounded-2xl flex items-center gap-2 sm:gap-3 text-xs sm:text-sm text-white font-medium hover:-translate-y-1 transition-transform duration-300">
                    <span className="text-evo-purple drop-shadow-[0_0_5px_rgba(157,123,255,0.5)]">{step.icon}</span>
                    {step.label}
                  </div>
                </div>
                {i < pipelineSteps.length - 1 && (
                  <ArrowRight className="w-4 h-4 text-evo-purple hidden sm:block" />
                )}
              </div>
            ))}
          </div>
        </div>
      </div>
    </section>
  );
}
