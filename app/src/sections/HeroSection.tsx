import { useEffect, useRef } from 'react';
import { Activity, Brain, Zap } from 'lucide-react';

const AudioVisualizer = () => {
  const canvasRef = useRef<HTMLCanvasElement>(null);

  useEffect(() => {
    const canvas = canvasRef.current;
    if (!canvas) return;
    const ctx = canvas.getContext('2d');
    if (!ctx) return;

    const bars = 48;
    const barWidth = 6;
    const gap = 4;
    const barHeights = new Array(bars).fill(0).map(() => Math.random());
    const targetHeights = new Array(bars).fill(0).map(() => Math.random());
    let frame = 0;
    let animId: number;

    const animate = () => {
      frame++;
      ctx.clearRect(0, 0, canvas.width, canvas.height);

      for (let i = 0; i < bars; i++) {
        if (frame % 10 === 0) {
          targetHeights[i] = 0.2 + Math.random() * 0.8;
        }
        barHeights[i] += (targetHeights[i] - barHeights[i]) * 0.1;

        const h = barHeights[i] * canvas.height * 0.8;
        const x = i * (barWidth + gap);
        const y = (canvas.height - h) / 2;

        const gradient = ctx.createLinearGradient(0, y + h, 0, y);
        gradient.addColorStop(0, '#9D7BFF');
        gradient.addColorStop(1, '#00F0FF');

        ctx.fillStyle = gradient;
        ctx.shadowColor = '#00F0FF';
        ctx.shadowBlur = 15;
        ctx.beginPath();
        ctx.roundRect(x, y, barWidth, h, 3);
        ctx.fill();
      }

      animId = requestAnimationFrame(animate);
    };

    animate();
    return () => cancelAnimationFrame(animId);
  }, []);

  return <canvas ref={canvasRef} width={480} height={400} className="w-full max-w-[480px]" />;
};

export default function HeroSection() {
  return (
    <section id="home" className="min-h-screen flex items-center relative overflow-hidden bg-evo-bg">
      {/* Background gradients */}
      <div className="absolute top-[-10%] left-[-10%] w-[500px] h-[500px] rounded-full bg-evo-purple/20 blur-[120px] mix-blend-screen animate-pulse-glow pointer-events-none" />
      <div className="absolute bottom-[-10%] right-[-10%] w-[600px] h-[600px] rounded-full bg-evo-cyan/10 blur-[150px] mix-blend-screen animate-pulse-glow pointer-events-none" style={{ animationDelay: '1.5s' }} />

      <div className="max-w-7xl mx-auto px-4 sm:px-6 py-12 md:py-20 w-full">
        <div className="grid lg:grid-cols-2 gap-8 lg:gap-12 items-center">
          {/* Left column */}
          <div className="space-y-8">
            <div className="inline-flex items-center gap-2 px-4 py-2 bg-evo-purple/10 border border-evo-purple/30 text-evo-purple text-xs font-semibold rounded-full uppercase tracking-wider backdrop-blur-md">
              <Activity className="w-3 h-3 animate-pulse" />
              AI-Powered Emotion Detection
            </div>

            <h1 className="font-display text-4xl sm:text-5xl lg:text-7xl font-bold text-white leading-[1.1] tracking-tight">
              Turn Speech into<br />
              <span className="text-gradient">Understanding</span>
            </h1>

            <p className="text-lg text-evo-text-secondary max-w-lg leading-relaxed font-light">
              Dual-model architecture combining classical machine learning and deep convolutional
              networks for clinical-grade emotion recognition from voice.
            </p>

            <div className="flex flex-wrap gap-4 pt-2">
              <a
                href="#analyze"
                className="glass-button inline-flex items-center px-8 py-4 bg-evo-purple text-white font-medium text-sm rounded-xl"
              >
                Analyze Audio
              </a>
              <a
                href="#research"
                className="glass-button inline-flex items-center px-8 py-4 bg-white/5 border border-white/10 text-white font-medium text-sm rounded-xl hover:bg-white/10"
              >
                View Research
              </a>
            </div>

            <div className="flex flex-wrap gap-6 sm:gap-10 pt-6">
              <div>
                <div className="font-display text-3xl font-bold text-evo-purple">84.7%</div>
                <div className="text-[10px] text-evo-text-tertiary uppercase tracking-widest mt-1">CNN Accuracy</div>
              </div>
              <div>
                <div className="font-display text-3xl font-bold text-evo-cyan">72.4%</div>
                <div className="text-[10px] text-evo-text-tertiary uppercase tracking-widest mt-1">RF Accuracy</div>
              </div>
              <div>
                <div className="font-display text-3xl font-bold text-evo-coral">4</div>
                <div className="text-[10px] text-evo-text-tertiary uppercase tracking-widest mt-1">Emotions</div>
              </div>
            </div>

            <div className="flex flex-wrap items-center gap-4 sm:gap-6 pt-2 text-xs text-evo-text-tertiary">
              <div className="flex items-center gap-1.5">
                <Brain className="w-3.5 h-3.5" />
                <span className="uppercase tracking-wider">Dual ML Models</span>
              </div>
              <div className="flex items-center gap-1.5">
                <Zap className="w-3.5 h-3.5" />
                <span className="uppercase tracking-wider">Real-time</span>
              </div>
            </div>
          </div>

          {/* Right column - Audio Visualizer */}
          <div className="hidden lg:flex justify-center items-center animate-float relative z-10">
            <div className="absolute inset-0 bg-evo-purple/10 blur-[100px] rounded-full pointer-events-none" />
            <AudioVisualizer />
          </div>
        </div>
      </div>
    </section>
  );
}
