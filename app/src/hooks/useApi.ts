import { useState, useCallback } from 'react';
import type { PredictionResponse, MetricsResponse } from '@/types';

// Determine the backend API URL. Uses environment variable in production, falls back to localhost for dev.
const IS_LOCALHOST = typeof window !== 'undefined' && ['localhost', '127.0.0.1'].includes(window.location.hostname);
const API_BASE = import.meta.env.VITE_API_URL?.trim() || (IS_LOCALHOST ? 'http://localhost:8000' : window.location.origin);

function getErrorMessage(error: unknown, fallback: string) {
  if (error instanceof TypeError && error.message === 'Failed to fetch') {
    return 'Backend API is not reachable. Ensure the FastAPI server is running and VITE_API_URL is set correctly.';
  }
  return error instanceof Error ? error.message : fallback;
}

/**
 * Custom React hook to manage communication with the FastAPI backend.
 * Handles loading states, error catching, and the actual HTTP requests.
 */
export function useApi() {
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState<string | null>(null);

  /**
   * Uploads a standard audio file (e.g., .wav, .mp3) to the backend for emotion prediction.
   * Sends the data as `multipart/form-data`.
   */
  const predictFile = useCallback(async (file: File): Promise<PredictionResponse | null> => {
    setLoading(true);
    setError(null);
    try {
      const formData = new FormData();
      formData.append('file', file);

      const response = await fetch(`${API_BASE}/api/predict`, {
        method: 'POST',
        body: formData,
      });

      if (!response.ok) {
        const err = await response.json();
        throw new Error(err.detail || 'Prediction failed');
      }

      return await response.json();
    } catch (err) {
      setError(getErrorMessage(err, 'Failed to process audio'));
      return null;
    } finally {
      setLoading(false);
    }
  }, []);

  /**
   * Sends real-time recorded microphone audio to the backend.
   * Since the microphone records in a raw web format, it sends a Base64 encoded string.
   */
  const predictLive = useCallback(async (audioBase64: string): Promise<PredictionResponse | null> => {
    setLoading(true);
    setError(null);
    try {
      // Sends the base64 string as JSON instead of FormData
      const response = await fetch(`${API_BASE}/api/predict-live`, {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ audio_base64: audioBase64, format: 'wav' }),
      });

      if (!response.ok) {
        const err = await response.json();
        throw new Error(err.detail || 'Prediction failed');
      }

      return await response.json();
    } catch (err) {
      setError(getErrorMessage(err, 'Failed to process audio'));
      return null;
    } finally {
      setLoading(false);
    }
  }, []);

  /**
   * Fetches the performance metrics (Accuracy, Confusion Matrix) of both the CNN and RF models.
   * Used to populate the Comparison Section dashboard.
   */
  const getMetrics = useCallback(async (): Promise<MetricsResponse | null> => {
    try {
      const response = await fetch(`${API_BASE}/api/metrics`);
      if (!response.ok) throw new Error('Failed to fetch metrics');
      return await response.json();
    } catch (err) {
      setError(getErrorMessage(err, 'Failed to fetch metrics'));
      return null;
    }
  }, []);

  return { predictFile, predictLive, getMetrics, loading, error };
}
