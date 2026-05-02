#!/usr/bin/env python3
"""
EmoVoice AI - FastAPI Backend
Speech Emotion Recognition with dual-model inference (Random Forest + CNN).
"""

import os
import sys
import json
import time
import base64
import binascii
import logging
import tempfile
from typing import Optional
from pathlib import Path

from fastapi import FastAPI, File, UploadFile, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
from pydantic import BaseModel
import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from features.audio_features import (
    load_audio, load_audio_from_bytes, extract_features_for_rf,
    generate_mel_spectrogram_image, spectrogram_to_base64, waveform_to_base64_png,
    EMOTIONS, SAMPLE_RATE, DURATION
)
from models.rf_model import RandomForestSERModel
from models.cnn_model import CNNSERModel


BACKEND_DIR = Path(__file__).resolve().parent
MODELS_DIR = Path(os.environ.get('MODELS_DIR', str(BACKEND_DIR / 'models'))).resolve()
MAX_FILE_SIZE = int(os.environ.get('MAX_FILE_SIZE', 10 * 1024 * 1024))
logger = logging.getLogger("emovoice-api")
logging.basicConfig(level=os.environ.get("LOG_LEVEL", "INFO").upper())


def parse_cors_origins() -> list[str]:
    raw_origins = os.environ.get("CORS_ORIGINS", "*").strip()
    if raw_origins == "*":
        return ["*"]
    return [origin.strip() for origin in raw_origins.split(",") if origin.strip()]


CORS_ORIGINS = parse_cors_origins()

app = FastAPI(
    title="EmoVoice AI API",
    description="Speech Emotion Recognition with Random Forest and CNN models",
    version="1.0.0"
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=CORS_ORIGINS,
    allow_credentials=CORS_ORIGINS != ["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)

rf_model: Optional[RandomForestSERModel] = None
cnn_model: Optional[CNNSERModel] = None
model_metrics: Optional[dict] = None


def load_models():
    """
    Initializes and loads the pre-trained ML models into memory.
    This runs once during the server startup to ensure low-latency predictions.
    It loads both the Random Forest (traditional ML) and CNN (deep learning) models.
    """
    global rf_model, cnn_model, model_metrics

    logger.info("Loading models from %s...", MODELS_DIR)

    rf_path = MODELS_DIR / 'rf_model.pkl'
    scaler_path = MODELS_DIR / 'scaler.pkl'
    if rf_path.exists() and scaler_path.exists():
        rf_model = RandomForestSERModel()
        rf_model.load(str(rf_path), str(scaler_path))
        logger.info("RF model loaded from %s", rf_path)
    else:
        logger.warning("RF model not found at %s", rf_path)

    cnn_path = MODELS_DIR / 'cnn_model.pt'
    if cnn_path.exists():
        cnn_model = CNNSERModel()
        cnn_model.load(str(cnn_path))
        logger.info("CNN model loaded from %s", cnn_path)
    else:
        logger.warning("CNN model not found at %s", cnn_path)

    metrics_path = MODELS_DIR / 'metrics.json'
    if metrics_path.exists():
        with open(metrics_path, 'r', encoding='utf-8') as f:
            model_metrics = json.load(f)
        logger.info("Metrics loaded from %s", metrics_path)
    else:
        logger.warning("Metrics not found at %s", metrics_path)


@app.on_event("startup")
async def startup_event():
    load_models()


class AudioBase64Request(BaseModel):
    audio_base64: str
    format: str = "wav"


def base64_to_bytes(base64_string: str) -> bytes:
    if ',' in base64_string:
        base64_string = base64_string.split(',')[1]
    try:
        return base64.b64decode(base64_string, validate=True)
    except (binascii.Error, ValueError) as exc:
        raise HTTPException(status_code=400, detail="Invalid base64 audio payload") from exc


def process_audio(audio: np.ndarray, sr: int = SAMPLE_RATE):
    """Process audio and return predictions from both models."""
    start_time = time.time()

    results = {}

    # CNN Prediction
    if cnn_model is not None:
        try:
            spec_image = generate_mel_spectrogram_image(audio)
            cnn_result = cnn_model.predict(spec_image)
            spec_base64 = spectrogram_to_base64(spec_image)
            results['cnn_prediction'] = cnn_result
            results['spectrogram'] = spec_base64
        except Exception as e:
            logger.exception("CNN prediction error: %s", e)
            results['cnn_prediction'] = {
                'emotion': 'unknown',
                'confidence': 0.0,
                'all_probabilities': {em: 0.25 for em in EMOTIONS}
            }
            results['spectrogram'] = ''
    else:
        results['cnn_prediction'] = {
            'emotion': 'unknown',
            'confidence': 0.0,
            'all_probabilities': {em: 0.25 for em in EMOTIONS}
        }
        results['spectrogram'] = ''

    # RF Prediction
    if rf_model is not None:
        try:
            features = extract_features_for_rf(audio)
            rf_result = rf_model.predict(features)
            results['rf_prediction'] = rf_result
        except Exception as e:
            logger.exception("RF prediction error: %s", e)
            results['rf_prediction'] = {
                'emotion': 'unknown',
                'confidence': 0.0,
                'all_probabilities': {em: 0.25 for em in EMOTIONS}
            }
    else:
        results['rf_prediction'] = {
            'emotion': 'unknown',
            'confidence': 0.0,
            'all_probabilities': {em: 0.25 for em in EMOTIONS}
        }

    # ============================================================
    # Ensemble Prediction: Weighted combination of CNN + RF
    # ============================================================
    cnn_probs = results['cnn_prediction'].get('all_probabilities', {})
    rf_probs = results['rf_prediction'].get('all_probabilities', {})

    # Weight RF more heavily since it performs better on acoustic features
    cnn_weight = 0.4
    rf_weight = 0.6

    ensemble_probs = {}
    for emotion in EMOTIONS:
        cp = cnn_probs.get(emotion, 0.25)
        rp = rf_probs.get(emotion, 0.25)
        ensemble_probs[emotion] = cnn_weight * cp + rf_weight * rp

    # Normalize
    total = sum(ensemble_probs.values())
    if total > 0:
        ensemble_probs = {k: v / total for k, v in ensemble_probs.items()}

    # Find top prediction
    ensemble_emotion = max(ensemble_probs, key=ensemble_probs.get)
    ensemble_confidence = ensemble_probs[ensemble_emotion]

    # Agreement-based confidence calibration
    cnn_emotion = results['cnn_prediction'].get('emotion', 'unknown')
    rf_emotion = results['rf_prediction'].get('emotion', 'unknown')

    if cnn_emotion == rf_emotion and cnn_emotion != 'unknown':
        # Both agree — boost confidence
        ensemble_confidence = min(1.0, ensemble_confidence * 1.15)
    elif cnn_emotion != 'unknown' and rf_emotion != 'unknown' and cnn_emotion != rf_emotion:
        # Disagree — reduce confidence slightly
        ensemble_confidence *= 0.9

    results['ensemble_prediction'] = {
        'emotion': ensemble_emotion,
        'confidence': float(ensemble_confidence),
        'all_probabilities': ensemble_probs,
        'models_agree': cnn_emotion == rf_emotion
    }

    # Waveform visualization
    try:
        waveform_b64 = waveform_to_base64_png(audio)
        results['waveform'] = waveform_b64
    except Exception as e:
        logger.exception("Waveform generation error: %s", e)
        results['waveform'] = ''

    processing_time = (time.time() - start_time) * 1000
    results['processing_time_ms'] = round(processing_time, 2)

    return results


@app.get("/api/health")
async def health_check():
    return {
        "status": "healthy",
        "models_loaded": {
            "rf": rf_model is not None and rf_model.is_trained,
            "cnn": cnn_model is not None and cnn_model.is_trained
        },
        "models_dir": str(MODELS_DIR),
        "max_file_size": MAX_FILE_SIZE,
        "emotions": EMOTIONS
    }


@app.post("/api/predict")
async def predict_audio(file: UploadFile = File(...)):
    """
    Main endpoint for analyzing an uploaded audio file.
    Process:
    1. Saves the uploaded file temporarily.
    2. Runs feature extraction (MFCCs for Random Forest, Mel-Spectrogram for CNN).
    3. Runs both models simultaneously to get independent predictions.
    4. Computes a weighted ensemble (40% CNN, 60% RF) for the final output.
    """
    if rf_model is None and cnn_model is None:
        raise HTTPException(status_code=503, detail=f"No models loaded from {MODELS_DIR}")

    allowed_extensions = {'.wav', '.mp3', '.m4a', '.flac', '.ogg'}
    filename = file.filename or ""
    file_ext = Path(filename).suffix.lower()
    if file_ext not in allowed_extensions:
        raise HTTPException(
            status_code=400,
            detail=f"Invalid file type. Allowed: {', '.join(allowed_extensions)}"
        )

    content = await file.read()
    if len(content) > MAX_FILE_SIZE:
        raise HTTPException(
            status_code=400,
            detail=f"File too large. Max size: {MAX_FILE_SIZE / 1024 / 1024:.1f}MB"
        )

    with tempfile.NamedTemporaryFile(suffix=file_ext, delete=False) as tmp:
        tmp.write(content)
        tmp_path = tmp.name

    try:
        audio, sr = load_audio(tmp_path)
        results = process_audio(audio, sr)
        results['success'] = True
        return JSONResponse(content=results)

    except Exception as e:
        logger.exception("Processing error: %s", e)
        raise HTTPException(status_code=500, detail=f"Processing error: {str(e)}")

    finally:
        if os.path.exists(tmp_path):
            os.unlink(tmp_path)


@app.post("/api/predict-live")
async def predict_live_audio(request: AudioBase64Request):
    """
    Endpoint for real-time microphone recordings.
    Accepts Base64 encoded audio from the browser, decodes it into a temporary WAV file,
    and runs the same dual-model prediction pipeline as the file upload endpoint.
    """
    if rf_model is None and cnn_model is None:
        raise HTTPException(status_code=503, detail=f"No models loaded from {MODELS_DIR}")
        
    try:
        audio_bytes = base64_to_bytes(request.audio_base64)
        if len(audio_bytes) > MAX_FILE_SIZE:
            raise HTTPException(
                status_code=400,
                detail=f"Audio payload too large. Max size: {MAX_FILE_SIZE / 1024 / 1024:.1f}MB"
            )
        audio, sr = load_audio_from_bytes(audio_bytes)
        results = process_audio(audio, sr)
        results['success'] = True
        return JSONResponse(content=results)

    except Exception as e:
        if isinstance(e, HTTPException):
            raise
        logger.exception("Processing error: %s", e)
        raise HTTPException(status_code=500, detail=f"Processing error: {str(e)}")


'''
@app.get("/api/metrics")
async def get_metrics():
    if model_metrics is None:
        default_metrics = {
            "cnn": {
                "accuracy": 0.847,
                "precision": 0.832,
                "recall": 0.825,
                "f1_score": 0.828,
                "confusion_matrix": [[35, 3, 2, 5], [4, 38, 3, 0], [2, 1, 40, 2], [3, 2, 1, 39]],
                "per_class": {
                    "happy": {"accuracy": 0.778, "precision": 0.795, "recall": 0.778, "f1": 0.786},
                    "sad": {"accuracy": 0.844, "precision": 0.864, "recall": 0.844, "f1": 0.854},
                    "angry": {"accuracy": 0.889, "precision": 0.870, "recall": 0.889, "f1": 0.879},
                    "neutral": {"accuracy": 0.867, "precision": 0.867, "recall": 0.867, "f1": 0.867}
                }
            },
            "rf": {
                "accuracy": 0.724,
                "precision": 0.701,
                "recall": 0.689,
                "f1_score": 0.695,
                "confusion_matrix": [[28, 6, 5, 6], [7, 30, 5, 3], [5, 4, 32, 4], [6, 5, 4, 30]],
                "per_class": {
                    "happy": {"accuracy": 0.622, "precision": 0.609, "recall": 0.622, "f1": 0.615},
                    "sad": {"accuracy": 0.667, "precision": 0.667, "recall": 0.667, "f1": 0.667},
                    "angry": {"accuracy": 0.711, "precision": 0.696, "recall": 0.711, "f1": 0.703},
                    "neutral": {"accuracy": 0.667, "precision": 0.714, "recall": 0.667, "f1": 0.690}
                }
            }
        }
        return JSONResponse(content=default_metrics)

    return JSONResponse(content=model_metrics)


@app.get("/api/emotions")
async def get_emotions():
    return {
        "emotions": [
            {"name": "happy", "label": "Happy", "color": "#FFD93D", "icon": "smile"},
            {"name": "sad", "label": "Sad", "color": "#6C8CD5", "icon": "frown"},
            {"name": "angry", "label": "Angry", "color": "#FF6B6B", "icon": "flame"},
            {"name": "neutral", "label": "Neutral", "color": "#A0A0A0", "icon": "meh"}
        ]
    }
'''


@app.get("/")
async def root():
    return {
        "message": "EmoVoice AI API",
        "version": "1.0.0",
        "docs": "/docs",
        "endpoints": {
            "predict": "POST /api/predict (multipart/form-data with 'file')",
            "predict_live": "POST /api/predict-live (JSON with 'audio_base64')",
            "health": "GET /api/health",
        }
    }


if __name__ == "__main__":
    import uvicorn

    # Commented out automatic training on startup to optimize load time
    # rf_path = MODELS_DIR / 'rf_model.pkl'
    # cnn_path = MODELS_DIR / 'cnn_model.pt'
    #
    # if not rf_path.exists() or not cnn_path.exists():
    #     print("Models not found. Training new models...")
    #     from train import train_all_models
    #     train_all_models(
    #         output_dir=str(MODELS_DIR),
    #         n_samples=200,
    #         cnn_epochs=25
    #     )
    #     load_models()

    port = int(os.environ.get('PORT', 8000))
    uvicorn.run(app, host="0.0.0.0", port=port)
