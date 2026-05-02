import { useState, useRef, useCallback } from 'react';
import HeroSection from '@/sections/HeroSection';
import AudioInputSection from '@/sections/AudioInputSection';
import ResultsSection from '@/sections/ResultsSection';
import ComparisonSection from '@/sections/ComparisonSection';
import SpectrogramSection from '@/sections/SpectrogramSection';
import ResearchSection from '@/sections/ResearchSection';
import FooterSection from '@/sections/FooterSection';
import Navigation from '@/components/Navigation';
import type { PredictionResponse } from '@/types';

function App() {
  // State to hold the emotion prediction results returned from the API
  const [prediction, setPrediction] = useState<PredictionResponse | null>(null);
  
  // State to track when audio is actively being processed by the backend models
  const [isAnalyzing, setIsAnalyzing] = useState(false);
  
  // Reference used to automatically scroll down to the results section after analysis
  const resultsRef = useRef<HTMLDivElement>(null);

  // Callback triggered when the backend successfully returns emotion predictions
  const handlePrediction = useCallback((result: PredictionResponse) => {
    setPrediction(result);
    setIsAnalyzing(false);
    
    // Smoothly scroll the user down to the results section for better UX
    setTimeout(() => {
      resultsRef.current?.scrollIntoView({ behavior: 'smooth', block: 'start' });
    }, 300);
  }, []);

  // Callback triggered the moment a file is uploaded or recording is stopped
  const handleAnalyzing = useCallback(() => {
    setIsAnalyzing(true);
  }, []);

  const handleAnalysisComplete = useCallback(() => {
    setIsAnalyzing(false);
  }, []);

  return (
    <div className="min-h-screen bg-evo-bg">
      {/* Top navigation bar */}
      <Navigation />
      
      {/* Hero section with main title and visualizer */}
      <HeroSection />
      
      {/* Interactive section for audio upload and microphone recording */}
      <AudioInputSection
        onPrediction={handlePrediction}
        onAnalyzing={handleAnalyzing}
        onAnalysisComplete={handleAnalysisComplete}
        isAnalyzing={isAnalyzing}
      />
      
      {/* Wraps the Results section to allow auto-scrolling to it */}
      <div ref={resultsRef}>
        <ResultsSection prediction={prediction} isAnalyzing={isAnalyzing} />
      </div>
      
      {/* Compares CNN vs Random Forest metrics */}
      <ComparisonSection />
      
      {/* Displays the generated Mel-Spectrogram if a prediction exists */}
      <SpectrogramSection prediction={prediction} />
      
      {/* Educational documentation on how the models work */}
      <ResearchSection />
      <FooterSection />
    </div>
  );
}

export default App;
