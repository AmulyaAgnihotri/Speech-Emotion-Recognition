FROM python:3.10-slim

WORKDIR /app

# Install system dependencies for audio processing
RUN apt-get update && apt-get install -y \
    libsndfile1 \
    ffmpeg \
    && rm -rf /var/lib/apt/lists/*

# Copy requirements and install Python dependencies
COPY backend/requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# Copy backend code and trained model artifacts
COPY backend/ ./backend/

# Set environment variables
ENV MODELS_DIR=/app/backend/models
ENV PORT=8000
ENV PYTHONPATH=/app/backend

# Expose port
EXPOSE 8000

# Start server
CMD ["sh", "-c", "uvicorn backend.app:app --host 0.0.0.0 --port ${PORT:-8000}"]
