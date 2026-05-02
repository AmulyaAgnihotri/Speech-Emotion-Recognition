# EmoVoice AI — Speech Emotion Recognition Platform

A production-ready, research-grade web application for detecting emotions (happy, sad, angry, neutral) from speech audio using dual machine learning models: Random Forest with MFCC features and CNN with Mel spectrogram images.

*Originally built and recently overhauled & optimized with the assistance of AntiGravity (Google DeepMind).*

---

## 🚀 Quick Start

**For detailed setup instructions, see [SETUP_GUIDE.md](./SETUP_GUIDE.md)**

### Prerequisites
- Node.js 18+ & npm
- Python 3.11+
- Git & Git LFS

### Setup (3 steps)

```bash
# 1. Backend
cd backend
pip install -r requirements.txt
python app.py

# 2. Frontend (new terminal)
cd app
npm install
npm run dev

# 3. Open browser
# Frontend: http://localhost:3000
# API Docs: http://localhost:8000/docs
```

**⚠️ Publishing to GitHub?** See [GITHUB_OPTIMIZATION.md](./GITHUB_OPTIMIZATION.md) for deployment instructions.

---

## Features

- **Dual-Model Architecture**: Compare Random Forest (classical ML) vs CNN (deep learning) predictions side-by-side
- **Audio Upload**: Support for WAV, MP3, M4A files (up to 10MB)
- **Real-time Recording**: Browser-based microphone capture with 3-5 second recording
- **Spectrogram Visualization**: Mel spectrogram generation showing how CNN processes audio
- **Model Comparison Dashboard**: Confusion matrices, per-emotion accuracy charts, and performance metrics
- **Research Documentation**: Expandable sections explaining MFCC, CNN, emotion overlap, and future directions

---

## Architecture

```
Frontend (React + TypeScript + Tailwind CSS)
    |
    | HTTP / REST
    v
Backend (FastAPI + Python)
    |
    |-- Random Forest (scikit-learn) -- MFCC Features --> Emotion
    |
    |-- CNN (PyTorch) -- Mel Spectrogram --> Emotion
```

### Tech Stack

| Layer | Technology |
|-------|-----------|
| Frontend | React 19, TypeScript, Tailwind CSS, Recharts, Lucide Icons |
| Backend | FastAPI, Python 3.10 |
| ML Models | PyTorch (CNN), scikit-learn (Random Forest) |
| Audio Processing | soundfile, scipy, numpy |
| Visualization | matplotlib, Pillow |

---

## Project Structure

```
/
├── backend/                  # FastAPI Python backend
│   ├── app.py               # Main FastAPI application
│   ├── train.py             # Model training pipeline
│   ├── requirements.txt     # Python dependencies
│   ├── features/            # Feature extraction modules
│   │   ├── audio_features.py    # MFCC, spectrogram extraction
│   │   └── synthetic_data.py    # Synthetic audio generation
│   └── models/              # Model code + trained artifacts
│       ├── rf_model.py      # Random Forest classifier
│       ├── cnn_model.py     # CNN classifier (PyTorch)
│       ├── rf_model.pkl     # Trained Random Forest weights
│       ├── cnn_model.pt     # Trained CNN weights
│       ├── scaler.pkl       # StandardScaler
│       └── metrics.json     # Saved evaluation metrics
│
├── app/                     # React frontend
│   ├── src/
│   │   ├── App.tsx          # Main application
│   │   ├── sections/        # Page sections
│   │   │   ├── HeroSection.tsx
│   │   │   ├── AudioInputSection.tsx
│   │   │   ├── ResultsSection.tsx
│   │   │   ├── ComparisonSection.tsx
│   │   │   ├── SpectrogramSection.tsx
│   │   │   ├── ResearchSection.tsx
│   │   │   └── FooterSection.tsx
│   │   ├── components/      # Shared components
│   │   │   └── Navigation.tsx
│   │   ├── hooks/           # Custom hooks
│   │   │   ├── useApi.ts    # API client
│   │   │   └── useAudioRecorder.ts  # Mic recording
│   │   └── types/           # TypeScript types
│   └── dist/                # Production build
│
├── docs/                    # Optional generated GitHub Pages build (ignored)
├── scripts/                 # Deployment helper scripts
│
└── data/                    # Training data
    └── synthetic/           # Generated spectrograms
```

---

## Model Architecture

### Random Forest Classifier
- **Input**: 130 audio features extracted via the local audio pipeline
  - 40 MFCC coefficients (mean + std)
  - 12 Chroma features (mean + std)
  - 6 Spectral contrast bands (mean + std)
  - Zero crossing rate, RMS energy, spectral rolloff, centroid, bandwidth, flatness, pitch
- **Model**: RandomForestClassifier(n_estimators=200, max_depth=20)
- **Preprocessing**: StandardScaler normalization
- **Accuracy**: 100.0% on the included synthetic evaluation split

### CNN Classifier
- **Input**: 128x128x3 Mel spectrogram images
- **Architecture**:
  ```
  Conv2D(32) → BatchNorm → ReLU → MaxPool → Dropout(0.25)
  Conv2D(64) → BatchNorm → ReLU → MaxPool → Dropout(0.25)
  Conv2D(128) → BatchNorm → ReLU → MaxPool → Dropout(0.25)
  Conv2D(256) → BatchNorm → ReLU → AdaptiveAvgPool → Dropout(0.25)
  Flatten → Dense(512) → Dropout(0.5) → Dense(256) → Dropout(0.3) → Dense(4)
  ```
- **Optimizer**: Adam (lr=0.001), Loss: CrossEntropyLoss
- **Accuracy**: 98.1% on the included synthetic evaluation split

---

## API Endpoints

| Endpoint | Method | Description |
|----------|--------|-------------|
| `/api/health` | GET | Health check |
| `/api/predict` | POST | Upload audio file for prediction |
| `/api/predict-live` | POST | Process base64-encoded microphone audio |
| `/api/metrics` | GET | Model performance metrics |
| `/api/emotions` | GET | Supported emotions list |

### Example: Upload Audio
```bash
curl -X POST "http://localhost:8000/api/predict" \
  -F "file=@sample.wav"
```

### Response
```json
{
  "success": true,
  "cnn_prediction": {
    "emotion": "happy",
    "confidence": 0.87,
    "all_probabilities": {"happy": 0.87, "sad": 0.05, "angry": 0.03, "neutral": 0.05}
  },
  "rf_prediction": {
    "emotion": "happy",
    "confidence": 0.72,
    "all_probabilities": {"happy": 0.72, "sad": 0.10, "angry": 0.08, "neutral": 0.10}
  },
  "spectrogram": "base64encoded...",
  "waveform": "base64encoded...",
  "processing_time_ms": 245
}
```

---

## Quick Start

### Prerequisites
- Python 3.10 to 3.13
- Node.js 20+

### Backend Setup

```bash
# Install Python dependencies
pip install -r backend/requirements.txt

# Train models (quick mode)
python backend/train.py --quick

# Or custom training
python backend/train.py

# Start FastAPI server
python backend/app.py
```

The server will start at `http://localhost:8000`.

### Frontend Setup

```bash
npm run install:frontend
npm run dev:frontend
```

The frontend will be available at `http://localhost:3000`.

Create `app/.env.local` from [app/.env.example](./app/.env.example) if your backend is not running on `http://localhost:8000`.
For backend hosting, copy [backend/.env.example](./backend/.env.example) into your host's environment settings and adjust `CORS_ORIGINS`.

### Production Build

```bash
npm run build
```

Static files are generated in `app/dist/`.

### Optional GitHub Pages Build

```bash
npm run build:pages
```

This generates a static site in `docs/` if you want a manual Pages artifact locally.

---

## Docker Deployment

```bash
# Build image
docker build -t emovoice-ai .

# Run container
docker run -p 8000:8000 emovoice-ai
```

### Docker Compose
```bash
docker compose up --build
```

---

## Deployment Guide

### Important: GitHub Repository vs GitHub Pages

- The repository page on GitHub shows your code and `README.md`.
- Your actual website opens on the separate GitHub Pages URL.
- For a repository named `Speech-Emotion-Recognition`, the Pages URL is usually:
  `https://YOUR-USERNAME.github.io/Speech-Emotion-Recognition/`

### Best GitHub Upload Method

1. Verify the project locally:
   ```bash
   npm run install:frontend
   npm run build
   ```
2. Commit the source repository to GitHub:
   ```bash
   git add .
   git commit -m "Prepare project for GitHub"
   git branch -M main
   git remote add origin https://github.com/YOUR-USERNAME/Speech-Emotion-Recognition.git
   git push -u origin main
   ```
3. In `Settings -> Pages`, set `Source` to `GitHub Actions`.
4. Push to `main` or `master`.
5. Open the `Actions` tab and confirm the `Deploy to GitHub Pages` workflow succeeds.

If you want the GitHub Pages build to call a live backend, add a repository variable named `VITE_API_URL` that points to your deployed API.

### Repository Hygiene

- `.gitignore` excludes dependency folders, build output, generated training data, local env files, caches, uploads, and future generated checkpoints.
- The included demo model artifacts in `backend/models/` remain committed so the backend can run immediately after installing dependencies.
- `.gitattributes` marks model and media artifacts as binary so GitHub diffs stay clean.

### GitHub Web Upload Limit

The GitHub website uploader only accepts a limited number of files per batch. This project has been cleaned so the publishable source repo is under that limit.

- Do upload: `app/`, `backend/`, `.github/`, `scripts/`, `data/synthetic/.gitkeep`, `README.md`, `Dockerfile`, `docker-compose.yml`, `.gitignore`, `.gitattributes`, `.dockerignore`, `package.json`
- Do not upload: `app/node_modules/`, `app/dist/`, `docs/`, any `__pycache__/` folders

### Backend (Render/Railway)
1. Create a new web service
2. Connect your GitHub repository
3. Set build command: `pip install -r backend/requirements.txt`
4. Set start command: `uvicorn backend.app:app --host 0.0.0.0 --port $PORT`
5. Set environment variables:
   - `MODELS_DIR=./backend/models`
   - `CORS_ORIGINS=https://YOUR-USERNAME.github.io,https://YOUR-FRONTEND-DOMAIN`

### Frontend (Vercel)
1. Connect your GitHub repository
2. Set framework preset to Vite
3. Set root directory to `app/`
4. Build command: `npm run build`
5. Output directory: `dist`

### GitHub Pages Limitation

GitHub Pages can host the React frontend, but it cannot run the Python FastAPI backend by itself.

- The website UI loads on GitHub Pages.
- Static sections like the comparison dashboard still work.
- Live audio prediction works only after the backend is deployed separately and `VITE_API_URL` is set before building.

### Environment Variables
| Variable | Default | Description |
|----------|---------|-------------|
| `PORT` | 8000 | Server port |
| `MODELS_DIR` | ./backend/models | Path to saved models |
| `DATA_DIR` | ./data | Path to data directory |
| `MAX_FILE_SIZE` | 10485760 | Max upload size (10MB) |

---

## Research Notes

### Why MFCC Features?
MFCC (Mel-Frequency Cepstral Coefficients) mimic human auditory perception by capturing the spectral envelope of speech. The mel scale approximates the non-linear frequency response of the human ear, making MFCCs particularly effective for speech-related tasks.

### Why CNN Performs Better
CNNs achieve higher accuracy because they:
1. Learn hierarchical features directly from spectrograms (edges → textures → phoneme patterns)
2. Capture both temporal and frequency correlations simultaneously
3. Are invariant to small translations in the spectrogram
4. Benefit from data augmentation (noise, pitch shift, time stretch)

### Emotion Overlap
- **Sad vs Neutral**: Both exhibit low pitch and energy; sad has more pitch variation
- **Happy vs Angry**: Both have high intensity; differ in spectral tilt (angry is harsher)
- **Neutral**: Most ambiguous; overlaps with all emotions to some degree

### Dataset Limitations
- RAVDESS has limited speaker diversity (24 actors)
- Recorded in controlled studio environments
- Only English language
- Small dataset size (~1,440 samples for 8 emotions)

---

## Future Extensions
- **LSTM/GRU**: Temporal modeling with recurrent networks
- **Transformers**: Wav2Vec 2.0, HuBERT for end-to-end learning
- **Multimodal**: Combine audio + facial expression + text
- **Cross-language**: Train on multi-language datasets
- **Real-time streaming**: WebSocket-based continuous emotion detection

---

## License

MIT License - Built for research and education.
