export interface EmotionPrediction {
  emotion: string;
  emotion_index: number;
  confidence: number;
  all_probabilities: Record<string, number>;
}

export interface EnsemblePrediction extends EmotionPrediction {
  models_agree?: boolean;
}

export interface PredictionResponse {
  success: boolean;
  cnn_prediction: EmotionPrediction;
  rf_prediction: EmotionPrediction;
  ensemble_prediction: EnsemblePrediction;
  spectrogram: string;
  waveform: string;
  processing_time_ms: number;
}

export interface ModelMetrics {
  accuracy: number;
  precision: number;
  recall: number;
  f1_score: number;
  confusion_matrix: number[][];
  per_class: Record<string, {
    accuracy: number;
    precision: number;
    recall: number;
    f1: number;
  }>;
}

export interface MetricsResponse {
  cnn: ModelMetrics;
  rf: ModelMetrics;
}

export const EMOTION_COLORS: Record<string, string> = {
  happy: '#FFD93D',
  sad: '#6C8CD5',
  angry: '#FF6B6B',
  neutral: '#A0A0A0',
};

export const EMOTION_LABELS: Record<string, string> = {
  happy: 'Happy',
  sad: 'Sad',
  angry: 'Angry',
  neutral: 'Neutral',
};
