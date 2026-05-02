# EmoVoice AI: Speech Emotion Recognition 🎙️🧠

![License](https://img.shields.io/badge/license-MIT-blue.svg)
![React](https://img.shields.io/badge/Frontend-React%20%2B%20Vite-61DAFB?logo=react)
![FastAPI](https://img.shields.io/badge/Backend-FastAPI-009688?logo=fastapi)
![Python](https://img.shields.io/badge/ML-Python%20%2B%20PyTorch-3776AB?logo=python)

A full-stack, machine-learning-powered web application that detects human emotions (Happy, Sad, Angry, Neutral) from spoken audio. EmoVoice AI leverages a dual-model architecture, combining a **Convolutional Neural Network (CNN)** for spectrogram analysis and a **Random Forest Classifier** for acoustic feature extraction, achieving high-accuracy ensemble predictions.

## ✨ Features

- **Real-Time Audio Analysis**: Record directly from your microphone or upload standard audio files (.wav, .mp3).
- **Dual-Model Inference Engine**: 
  - **CNN**: Analyzes Mel-Spectrogram visual representations.
  - **Random Forest**: Processes MFCCs, Chroma, and Mel features.
- **Ensemble Learning**: Intelligently weights CNN and RF outputs for robust confidence scoring.
- **Interactive Visualizations**: View generated waveforms and Mel-Spectrograms directly in the browser.
- **Modern UI/UX**: Fully responsive, accessible, and polished interface built with React, Tailwind CSS, and Lucide Icons.

## 🛠️ Tech Stack

### Frontend
- **Framework**: React 19 + TypeScript + Vite
- **Styling**: Tailwind CSS
- **Charts/Visualization**: Recharts
- **Testing**: Playwright
- **Deployment**: Vercel

### Backend
- **Framework**: FastAPI + Python 3.10+
- **Machine Learning**: PyTorch, Scikit-Learn
- **Audio Processing**: Librosa, SoundFile, NumPy
- **Deployment**: Render / Heroku / AWS

---

## 🚀 Setup & Local Development

### Prerequisites
- **Node.js** (v18+)
- **Python** (v3.10+)

### 1. Clone the Repository
```bash
git clone https://github.com/yourusername/speech-emotion-recognition.git
cd speech-emotion-recognition
```

### 2. Backend Setup (FastAPI + ML Models)
Open a terminal and set up the Python backend:
```bash
cd backend

# Create and activate a virtual environment (recommended)
python -m venv venv
# On Windows:
venv\Scripts\activate
# On Mac/Linux:
source venv/bin/activate

# Install dependencies
pip install -r requirements.txt

# Start the FastAPI server
python app.py
```
The backend will run at `http://localhost:8000`.

### 3. Frontend Setup (React + Vite)
Open a new terminal and set up the frontend:
```bash
cd app

# Install dependencies
npm install

# Start the Vite development server
npm run dev
```
The frontend will run at `http://localhost:3000`.

---

## 🌍 Production Deployment Guide

Since this is a Full-Stack application featuring a Python ML Backend, we recommend a split-deployment strategy:

### Part 1: Deploy Backend (Render / Heroku)
1. Create a new Web Service on [Render](https://render.com/).
2. Connect your GitHub repository.
3. Set the Root Directory to `backend`.
4. Build Command: `pip install -r requirements.txt`
5. Start Command: `uvicorn app:app --host 0.0.0.0 --port $PORT`
6. Once deployed, copy the live API URL (e.g., `https://emovoice-api.onrender.com`).

### Part 2: Deploy Frontend (Vercel)
1. Import your GitHub repository to [Vercel](https://vercel.com/).
2. Set the Framework Preset to **Vite**.
3. Set the Root Directory to `app`.
4. In the **Environment Variables** section, add:
   - `VITE_API_URL`: Paste your deployed backend URL here (e.g., `https://emovoice-api.onrender.com`).
5. Click **Deploy**.

*Note: Do not use GitHub Pages for this frontend, as it requires dynamic routing and API communication that is best handled by Vercel/Netlify.*

## 🤝 Contributing
Contributions, issues, and feature requests are welcome! Feel free to check the [issues page](https://github.com/yourusername/speech-emotion-recognition/issues).

## 📄 License
This project is licensed under the MIT License.
