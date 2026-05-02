# EmoVoice - Speech Emotion Recognition

A dual-model AI system for real-time speech emotion recognition using Random Forest and CNN models.

## 🎯 Features

- **Dual ML Models**: Random Forest (72.4% accuracy) + CNN (84.7% accuracy)
- **Real-time Analysis**: Process audio and get emotion predictions instantly
- **Comparison Mode**: Compare predictions from both models
- **Research Dashboard**: View performance metrics and model details
- **Modern UI**: Built with React, TypeScript, and Tailwind CSS

## 📋 Prerequisites

- **Node.js** 18+ and npm
- **Python** 3.11+
- **Git** (for version control)
- **Git LFS** (for large model files) - [Install Git LFS](https://git-lfs.github.com/)

## 🚀 Quick Start

### 1. Clone the Repository

```bash
git clone https://github.com/yourusername/speech-emotion-recognition.git
cd speech-emotion-recognition
```

### 2. Setup Frontend

```bash
cd app
npm install
npm run dev
```

The frontend will start at `http://localhost:3000`

### 3. Setup Backend

#### Option A: Using Conda (Recommended)

```bash
cd backend

# Create conda environment
conda create -n emovoice python=3.11
conda activate emovoice

# Install dependencies
pip install -r requirements.txt

# Start the server
python app.py
```

#### Option B: Using venv

```bash
cd backend

# Create virtual environment
python -m venv venv

# Activate venv
# On Windows:
venv\Scripts\activate
# On Linux/Mac:
source venv/bin/activate

# Install dependencies
pip install -r requirements.txt

# Start the server
python app.py
```

The backend API will run at `http://localhost:8000`

### 4. Access the Application

- **Frontend**: http://localhost:3000
- **API Documentation**: http://localhost:8000/docs

## 📁 Project Structure

```
├── app/                          # React Frontend
│   ├── src/
│   │   ├── components/          # Reusable React components
│   │   ├── sections/            # Page sections
│   │   ├── hooks/               # Custom React hooks
│   │   ├── types/               # TypeScript types
│   │   └── main.tsx
│   ├── package.json
│   ├── tsconfig.json
│   ├── vite.config.ts
│   └── tailwind.config.js
│
├── backend/                      # FastAPI Backend
│   ├── models/
│   │   ├── cnn_model.pt         # Pre-trained CNN model (Git LFS)
│   │   ├── rf_model.pkl         # Pre-trained RF model (Git LFS)
│   │   ├── cnn_model.py
│   │   └── rf_model.py
│   ├── features/
│   │   ├── audio_features.py
│   │   └── synthetic_data.py
│   ├── app.py                   # FastAPI application
│   ├── train.py                 # Model training script
│   └── requirements.txt
│
├── data/                         # Data directory
│   └── synthetic/               # Generated training data
│
└── scripts/                      # Utility scripts
```

## 🔧 Configuration

### Environment Variables

Create `.env` file in the backend directory:

```env
# Backend Configuration
UVICORN_HOST=0.0.0.0
UVICORN_PORT=8000
LOG_LEVEL=info
```

### Frontend API Configuration

The frontend automatically connects to `http://localhost:8000` by default. To change this, update the `VITE_API_URL` environment variable or modify the `useApi.ts` hook.

## 📊 Model Information

### Random Forest Model
- **File**: `backend/models/rf_model.pkl`
- **Accuracy**: 72.4%
- **Features**: 13 audio features
- **Emotions**: Happy, Sad, Angry, Neutral

### CNN Model
- **File**: `backend/models/cnn_model.pt`
- **Accuracy**: 84.7%
- **Architecture**: 4-layer CNN
- **Emotions**: Happy, Sad, Angry, Neutral

## 🏋️ Training Models

To retrain the models with custom data:

```bash
cd backend
python train.py --data_path path/to/audio/data
```

## 📦 Dependencies

### Frontend
- React 19.2
- TypeScript 5.9
- Tailwind CSS 3.4
- Vite 7.3
- Recharts 2.15 (for visualizations)
- Lucide React (for icons)

### Backend
- FastAPI 0.109
- Uvicorn 0.27
- PyTorch 2.8
- scikit-learn 1.7
- NumPy 2.2
- SciPy 1.16

## 🐛 Troubleshooting

### Backend API not reachable

```bash
# Check if backend is running
# Frontend error: "Backend API is not reachable"

# Solution: Start backend server
cd backend
python app.py
```

### Models not loading

```bash
# Ensure Git LFS is installed
git lfs install

# Pull model files
git lfs pull

# Or download manually from the repository
```

### Port already in use

```bash
# Change frontend port
cd app
npm run dev -- --port 3001

# Change backend port
cd backend
uvicorn app:app --port 8001
```

### Audio recording not working

- Ensure your browser has microphone permissions
- Check browser console for errors (F12)
- Verify HTTPS is used in production

## 🚢 Deployment

### Docker Deployment

```bash
docker-compose up --build
```

This will start both frontend and backend containers.

### Vercel (Frontend)

```bash
npm install -g vercel
cd app
vercel
```

### Heroku (Backend)

See `backend/README.md` for Heroku deployment instructions.

## 📝 API Endpoints

### Health Check
```
GET /health
```

### Analyze Audio
```
POST /analyze
Content-Type: multipart/form-data

- audio: audio file
- model: "cnn" | "rf" | "both"
```

### Get Metrics
```
GET /metrics
```

### Full API Docs
```
GET http://localhost:8000/docs
```

## 🤝 Contributing

1. Fork the repository
2. Create a feature branch (`git checkout -b feature/amazing-feature`)
3. Commit changes (`git commit -m 'Add amazing feature'`)
4. Push to branch (`git push origin feature/amazing-feature`)
5. Open a Pull Request

## 📄 License

This project is licensed under the MIT License - see the LICENSE file for details.

## 🙋 Support

For issues and questions:
- Open an [GitHub Issue](https://github.com/yourusername/speech-emotion-recognition/issues)
- Check existing discussions in [GitHub Discussions](https://github.com/yourusername/speech-emotion-recognition/discussions)

## 📚 References

- [FastAPI Documentation](https://fastapi.tiangolo.com/)
- [React Documentation](https://react.dev/)
- [PyTorch Documentation](https://pytorch.org/docs/)
- [Git LFS Documentation](https://git-lfs.github.com/)

---

**Made with ❤️ for emotion recognition research**
