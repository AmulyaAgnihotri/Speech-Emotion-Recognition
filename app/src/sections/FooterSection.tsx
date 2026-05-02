import { Mic } from 'lucide-react';

const navLinks = [
  { label: 'Home', href: '#home' },
  { label: 'Analyze', href: '#analyze' },
  { label: 'Compare', href: '#compare' },
  { label: 'Research', href: '#research' },
];

const techStack = ['Python', 'FastAPI', 'React', 'PyTorch', 'scikit-learn'];

export default function FooterSection() {
  return (
    <footer className="py-16 border-t border-white/10 relative z-10 bg-black/20 backdrop-blur-sm">
      <div className="max-w-6xl mx-auto px-6">
        <div className="flex flex-col md:flex-row items-start md:items-center justify-between gap-6">
          <div className="flex items-center gap-3">
            <div className="p-1.5 bg-evo-purple/10 rounded-lg">
              <Mic className="w-4 h-4 text-evo-purple" />
            </div>
            <span className="font-display font-bold text-lg text-white tracking-tight">EmoVoice<span className="text-evo-cyan">.</span></span>
          </div>

          <nav className="flex gap-6">
            {navLinks.map((link) => (
              <a
                key={link.label}
                href={link.href}
                className="text-xs font-medium uppercase tracking-[2px] text-evo-text-secondary hover:text-white transition-colors"
              >
                {link.label}
              </a>
            ))}
          </nav>
        </div>

        <div className="border-t border-white/10 my-8" />

        <div className="flex flex-col md:flex-row items-start md:items-center justify-between gap-4">
          <p className="text-xs text-evo-text-tertiary">
            Built for research and education. Speech Emotion Recognition using dual ML models. 
            <span className="block mt-1 sm:inline sm:mt-0 sm:ml-1">
              By <span className="text-transparent bg-clip-text bg-gradient-to-r from-evo-cyan to-evo-purple font-medium hover:opacity-80 transition-opacity cursor-default">Amulya Agnihotri</span>
            </span>
          </p>

          <div className="flex flex-wrap gap-2">
            {techStack.map((tech) => (
              <span
                key={tech}
                className="px-3 py-1 text-[10px] font-medium uppercase tracking-widest bg-black/40 text-evo-text-secondary rounded-full border border-white/5"
              >
                {tech}
              </span>
            ))}
          </div>

          <span className="text-xs font-mono text-evo-text-tertiary">2026</span>
        </div>
      </div>
    </footer>
  );
}
