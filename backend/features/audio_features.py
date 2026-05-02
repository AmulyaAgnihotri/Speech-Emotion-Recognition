"""
Audio feature extraction for Speech Emotion Recognition.
Supports both MFCC features (for Random Forest) and Mel Spectrogram images (for CNN).
Uses soundfile + scipy + numpy (no torchaudio dependency).
"""

import numpy as np
from scipy import signal
from scipy.fft import dct
from PIL import Image
import io
import base64
import soundfile as sf
import os
import tempfile

# Emotion mapping
EMOTIONS = ['happy', 'sad', 'angry', 'neutral']
EMOTION_LABELS = {0: 'happy', 1: 'sad', 2: 'angry', 3: 'neutral'}
LABEL_TO_INDEX = {v: k for k, v in EMOTION_LABELS.items()}

# Audio parameters
SAMPLE_RATE = 22050
DURATION = 15.0  # seconds (increased from 3.0 for better analysis)
N_MFCC = 40
N_MELS = 128
N_FFT = 2048
HOP_LENGTH = 512
SPEC_WIDTH = 128  # CNN input width
SPEC_HEIGHT = 128  # CNN input height


def load_audio(file_path: str, target_sr: int = SAMPLE_RATE, duration: float = DURATION):
    """Load audio file and resample to target sample rate."""
    try:
        # Use soundfile for loading
        audio, sr = sf.read(file_path, dtype='float32')

        # Convert to mono
        if len(audio.shape) > 1:
            audio = np.mean(audio, axis=1)

        # Resample if needed
        if sr != target_sr:
            num_samples = int(len(audio) * target_sr / sr)
            audio = signal.resample(audio, num_samples)

        # Trim silence from beginning and end
        audio = trim_silence(audio, threshold=0.01)

        # Trim or pad to target duration
        target_length = int(target_sr * duration)
        if len(audio) > target_length:
            audio = audio[:target_length]
        else:
            audio = np.pad(audio, (0, target_length - len(audio)), mode='constant')

        return audio, target_sr
    except Exception as e:
        raise ValueError(f"Failed to load audio: {str(e)}")


def trim_silence(audio: np.ndarray, threshold: float = 0.01, frame_length: int = 2048):
    """Trim leading and trailing silence from audio."""
    energy = np.array([
        np.sqrt(np.mean(audio[i:i+frame_length]**2))
        for i in range(0, len(audio) - frame_length, frame_length // 2)
    ])
    
    if len(energy) == 0:
        return audio
    
    # Find first and last frames above threshold
    active = np.where(energy > threshold)[0]
    if len(active) == 0:
        return audio
    
    start = max(0, active[0] * (frame_length // 2) - frame_length)
    end = min(len(audio), (active[-1] + 1) * (frame_length // 2) + frame_length)
    
    return audio[start:end]


def load_audio_from_bytes(audio_bytes: bytes, target_sr: int = SAMPLE_RATE, duration: float = DURATION):
    """Load audio from bytes (for microphone input)."""
    with tempfile.NamedTemporaryFile(suffix='.wav', delete=False) as f:
        f.write(audio_bytes)
        temp_path = f.name
    try:
        audio, sr = load_audio(temp_path, target_sr, duration)
        return audio, sr
    finally:
        os.unlink(temp_path)


def pre_emphasis(audio: np.ndarray, coef: float = 0.97):
    """Apply pre-emphasis filter to audio signal."""
    return np.append(audio[0], audio[1:] - coef * audio[:-1])


def mel_filterbanks(sr: int, n_fft: int, n_mels: int = N_MELS):
    """Create mel filterbank matrix."""
    # Convert frequencies to mel scale
    def hz_to_mel(hz):
        return 2595 * np.log10(1 + hz / 700.0)

    def mel_to_hz(mel):
        return 700 * (10 ** (mel / 2595.0) - 1)

    # Mel points
    low_freq = 0
    high_freq = sr // 2
    mel_low = hz_to_mel(low_freq)
    mel_high = hz_to_mel(high_freq)
    mel_points = np.linspace(mel_low, mel_high, n_mels + 2)
    hz_points = mel_to_hz(mel_points)

    # FFT bin centers
    fft_bins = np.floor((n_fft + 1) * hz_points / sr).astype(int)

    # Create filterbank
    fbank = np.zeros((n_mels, n_fft // 2 + 1))
    for m in range(1, n_mels + 1):
        f_m_minus = fft_bins[m - 1]
        f_m = fft_bins[m]
        f_m_plus = fft_bins[m + 1]

        for k in range(f_m_minus, f_m):
            if f_m != f_m_minus:
                fbank[m - 1, k] = (k - f_m_minus) / (f_m - f_m_minus)
        for k in range(f_m, f_m_plus):
            if f_m_plus != f_m:
                fbank[m - 1, k] = (f_m_plus - k) / (f_m_plus - f_m)

    return fbank


def compute_mel_spectrogram(audio: np.ndarray, sr: int = SAMPLE_RATE):
    """Compute mel spectrogram from audio."""
    audio = pre_emphasis(audio)

    # STFT
    f, t, stft_matrix = signal.stft(
        audio, fs=sr, nperseg=N_FFT, noverlap=N_FFT - HOP_LENGTH
    )
    magnitude = np.abs(stft_matrix)
    power = magnitude ** 2

    # Apply mel filterbank
    mel_fb = mel_filterbanks(sr, N_FFT, N_MELS)
    mel_spec = np.dot(mel_fb, power)

    # Convert to dB
    mel_spec_db = 10 * np.log10(mel_spec + 1e-10)

    return mel_spec_db, mel_spec, mel_fb


def compute_mfcc(audio: np.ndarray, sr: int = SAMPLE_RATE, n_mfcc: int = N_MFCC):
    """Compute MFCC features from audio."""
    mel_spec_db, mel_spec, mel_fb = compute_mel_spectrogram(audio, sr)

    # DCT to get MFCC
    mfcc = dct(mel_spec_db, axis=0, type=2, norm='ortho')[:n_mfcc]

    return mfcc, mel_spec_db, mel_fb


def extract_segment_features(audio_segment: np.ndarray, sr: int = SAMPLE_RATE):
    """
    Extract features from a single audio segment.
    Returns a feature vector for one segment.
    """
    audio_proc = pre_emphasis(audio_segment)
    features = []

    # 1. MFCC features (n_mfcc coefficients x 2 stats = 80 features)
    mfcc, _, _ = compute_mfcc(audio_proc, sr, N_MFCC)
    mfcc_mean = np.mean(mfcc, axis=1)
    mfcc_std = np.std(mfcc, axis=1)
    features.extend(mfcc_mean)
    features.extend(mfcc_std)

    # 2. Chroma features (12 bins x 2 stats = 24 features)
    chroma = extract_chroma(audio_proc, sr)
    chroma_mean = np.mean(chroma, axis=1)
    chroma_std = np.std(chroma, axis=1)
    features.extend(chroma_mean)
    features.extend(chroma_std)

    # 3. Spectral Contrast (6 bands x 2 stats = 12 features)
    spec_contrast = extract_spectral_contrast(audio_proc, sr)
    spec_contrast_mean = np.mean(spec_contrast, axis=1)
    spec_contrast_std = np.std(spec_contrast, axis=1)
    features.extend(spec_contrast_mean)
    features.extend(spec_contrast_std)

    # 4. Zero Crossing Rate (2 features)
    zcr = compute_zero_crossing_rate(audio_proc)
    features.append(np.mean(zcr))
    features.append(np.std(zcr))

    # 5. RMS Energy (2 features)
    rms = compute_rms_energy(audio_proc)
    features.append(np.mean(rms))
    features.append(np.std(rms))

    # 6. Spectral Rolloff (2 features)
    rolloff = extract_spectral_rolloff(audio_proc, sr)
    features.append(np.mean(rolloff))
    features.append(np.std(rolloff))

    # 7. Spectral Centroid (2 features)
    centroid = extract_spectral_centroid(audio_proc, sr)
    features.append(np.mean(centroid))
    features.append(np.std(centroid))

    # 8. Spectral Bandwidth (2 features)
    bandwidth = extract_spectral_bandwidth(audio_proc, sr)
    features.append(np.mean(bandwidth))
    features.append(np.std(bandwidth))

    # 9. Spectral Flatness (2 features)
    flatness = extract_spectral_flatness(audio_proc, sr)
    features.append(np.mean(flatness))
    features.append(np.std(flatness))

    # 10. Fundamental Frequency / Pitch (2 features)
    pitch = extract_pitch(audio_proc, sr)
    features.append(np.mean(pitch))
    features.append(np.std(pitch))

    return np.array(features, dtype=np.float32)


def extract_features_for_rf(audio: np.ndarray, sr: int = SAMPLE_RATE):
    """
    Extract comprehensive audio features for Random Forest classifier.
    Uses segment-based extraction with overlapping windows for richer features.
    For short audio (<3s), extracts from the whole signal.
    For longer audio, splits into overlapping 3s segments and aggregates.
    Returns a fixed-size feature vector (130 features).
    """
    audio_length_sec = len(audio) / sr
    segment_duration = 3.0  # seconds
    segment_length = int(sr * segment_duration)
    hop = segment_length // 2  # 50% overlap

    if audio_length_sec <= segment_duration + 0.5:
        # Short audio: extract from whole signal
        return extract_segment_features(audio, sr)

    # Long audio: extract from overlapping segments and aggregate
    segment_features = []
    for start in range(0, len(audio) - segment_length + 1, hop):
        segment = audio[start:start + segment_length]
        # Skip mostly-silent segments
        rms = np.sqrt(np.mean(segment ** 2))
        if rms < 0.005:
            continue
        features = extract_segment_features(segment, sr)
        segment_features.append(features)

    if len(segment_features) == 0:
        # Fallback to whole signal
        return extract_segment_features(audio, sr)

    segment_features = np.array(segment_features)

    # Aggregate: use mean across segments
    # This produces the same 130-dimensional vector as single-segment extraction
    aggregated = np.mean(segment_features, axis=0)

    return aggregated.astype(np.float32)


def extract_chroma(audio: np.ndarray, sr: int):
    """Extract chroma features."""
    f, t, stft_matrix = signal.stft(audio, fs=sr, nperseg=N_FFT, noverlap=N_FFT - HOP_LENGTH)
    magnitude = np.abs(stft_matrix)

    n_chroma = 12
    chroma = np.zeros((n_chroma, magnitude.shape[1]))
    freq_per_bin = sr / N_FFT

    for i in range(magnitude.shape[0]):
        freq = i * freq_per_bin
        if freq > 0:
            midi_note = 69 + 12 * np.log2(freq / 440.0)
            chroma_bin = int(round(midi_note)) % n_chroma
            if 0 <= chroma_bin < n_chroma:
                chroma[chroma_bin, :] += magnitude[i, :]

    # Normalize per time frame
    chroma_sum = np.sum(chroma, axis=0, keepdims=True)
    with np.errstate(divide='ignore', invalid='ignore'):
        chroma = np.where(chroma_sum > 0, chroma / chroma_sum, 0)

    return chroma


def extract_spectral_contrast(audio: np.ndarray, sr: int, n_bands: int = 6):
    """Extract spectral contrast features."""
    f, t, stft_matrix = signal.stft(audio, fs=sr, nperseg=N_FFT, noverlap=N_FFT - HOP_LENGTH)
    magnitude = np.abs(stft_matrix)

    contrast = np.zeros((n_bands, magnitude.shape[1]))
    freq_bins = magnitude.shape[0]
    band_edges = np.linspace(0, freq_bins, n_bands + 1, dtype=int)

    for band in range(n_bands):
        start, end = band_edges[band], band_edges[band + 1]
        if end > start:
            band_mag = magnitude[start:end, :]
            peak = np.percentile(band_mag, 99, axis=0)
            valley = np.percentile(band_mag, 1, axis=0)
            contrast[band, :] = peak - valley

    return contrast


def compute_zero_crossing_rate(audio: np.ndarray, frame_length: int = 2048, hop_length: int = 512):
    """Compute zero crossing rate."""
    frames = []
    for i in range(0, len(audio) - frame_length, hop_length):
        frame = audio[i:i + frame_length]
        zcr = np.sum(np.abs(np.diff(np.sign(frame)))) / (2 * len(frame))
        frames.append(zcr)
    return np.array(frames) if frames else np.array([0.0])


def compute_rms_energy(audio: np.ndarray, frame_length: int = 2048, hop_length: int = 512):
    """Compute RMS energy."""
    frames = []
    for i in range(0, len(audio) - frame_length, hop_length):
        frame = audio[i:i + frame_length]
        rms = np.sqrt(np.mean(frame ** 2))
        frames.append(rms)
    return np.array(frames) if frames else np.array([0.0])


def extract_spectral_rolloff(audio: np.ndarray, sr: int, roll_percent: float = 0.85):
    """Extract spectral rolloff frequency."""
    f, t, stft_matrix = signal.stft(audio, fs=sr, nperseg=N_FFT, noverlap=N_FFT - HOP_LENGTH)
    magnitude = np.abs(stft_matrix)

    rolloff = []
    for i in range(magnitude.shape[1]):
        frame_mag = magnitude[:, i]
        total_energy = np.sum(frame_mag)
        if total_energy > 0:
            cumulative = np.cumsum(frame_mag)
            threshold = roll_percent * total_energy
            idx = np.searchsorted(cumulative, threshold)
            freq = idx * sr / N_FFT
            rolloff.append(freq)
        else:
            rolloff.append(0)
    return np.array(rolloff)


def extract_spectral_centroid(audio: np.ndarray, sr: int):
    """Extract spectral centroid."""
    f, t, stft_matrix = signal.stft(audio, fs=sr, nperseg=N_FFT, noverlap=N_FFT - HOP_LENGTH)
    magnitude = np.abs(stft_matrix)

    freqs = np.linspace(0, sr / 2, magnitude.shape[0])
    centroid = []
    for i in range(magnitude.shape[1]):
        frame_mag = magnitude[:, i]
        sum_mag = np.sum(frame_mag)
        if sum_mag > 0:
            centroid.append(np.sum(freqs * frame_mag) / sum_mag)
        else:
            centroid.append(0)
    return np.array(centroid)


def extract_spectral_bandwidth(audio: np.ndarray, sr: int, p: int = 2):
    """Extract spectral bandwidth."""
    f, t, stft_matrix = signal.stft(audio, fs=sr, nperseg=N_FFT, noverlap=N_FFT - HOP_LENGTH)
    magnitude = np.abs(stft_matrix)

    freqs = np.linspace(0, sr / 2, magnitude.shape[0])
    centroid = extract_spectral_centroid(audio, sr)

    bandwidth = []
    for i in range(magnitude.shape[1]):
        frame_mag = magnitude[:, i]
        sum_mag = np.sum(frame_mag)
        if sum_mag > 0:
            bw = np.sum(((freqs - centroid[i]) ** p) * frame_mag / sum_mag) ** (1.0 / p)
            bandwidth.append(bw)
        else:
            bandwidth.append(0)
    return np.array(bandwidth)


def extract_spectral_flatness(audio: np.ndarray, sr: int):
    """Extract spectral flatness."""
    f, t, stft_matrix = signal.stft(audio, fs=sr, nperseg=N_FFT, noverlap=N_FFT - HOP_LENGTH)
    magnitude = np.abs(stft_matrix)

    flatness = []
    for i in range(magnitude.shape[1]):
        frame_mag = magnitude[:, i]
        geo_mean = np.exp(np.mean(np.log(frame_mag + 1e-10)))
        arith_mean = np.mean(frame_mag)
        if arith_mean > 0:
            flatness.append(geo_mean / arith_mean)
        else:
            flatness.append(0)
    return np.array(flatness)


def extract_pitch(audio: np.ndarray, sr: int):
    """Extract fundamental frequency using autocorrelation."""
    frame_length = 2048
    hop_length = 512
    pitches = []

    for i in range(0, len(audio) - frame_length, hop_length):
        frame = audio[i:i + frame_length]
        autocorr = np.correlate(frame, frame, mode='full')
        autocorr = autocorr[len(autocorr) // 2:]

        min_lag = int(sr / 500)
        max_lag = int(sr / 50)

        if len(autocorr) > max_lag:
            peak_idx = np.argmax(autocorr[min_lag:max_lag]) + min_lag
            pitch = sr / peak_idx if peak_idx > 0 else 0
            pitches.append(pitch)
        else:
            pitches.append(0)

    return np.array(pitches) if pitches else np.array([0.0])


def generate_mel_spectrogram_image(audio: np.ndarray, sr: int = SAMPLE_RATE):
    """
    Generate a mel spectrogram image for CNN input.
    Returns a PIL Image of size (128, 128, 3).
    """
    mel_spec_db, _, _ = compute_mel_spectrogram(audio, sr)

    # Normalize to 0-255 range
    mel_spec_db = mel_spec_db - mel_spec_db.min()
    if mel_spec_db.max() > 0:
        mel_spec_db = (mel_spec_db / mel_spec_db.max()) * 255

    # Resize to SPEC_WIDTH x SPEC_HEIGHT
    mel_spec_resized = np.array(
        Image.fromarray(mel_spec_db.astype(np.uint8)).resize((SPEC_WIDTH, SPEC_HEIGHT))
    )

    # Apply viridis colormap
    spec_image = apply_viridis_colormap(mel_spec_resized)

    return Image.fromarray(spec_image)


def apply_viridis_colormap(gray_image: np.ndarray):
    """Apply matplotlib viridis colormap to grayscale image."""
    viridis_colors = np.array([
        [68, 1, 84], [72, 33, 114], [67, 62, 133], [56, 88, 140],
        [45, 112, 142], [37, 133, 142], [30, 155, 138], [42, 176, 127],
        [69, 195, 113], [101, 210, 96], [137, 222, 78], [177, 231, 58],
        [220, 227, 46], [253, 231, 36]
    ], dtype=np.uint8)

    normalized = (gray_image.astype(np.float32) / 255.0 * (len(viridis_colors) - 1)).astype(np.int32)
    normalized = np.clip(normalized, 0, len(viridis_colors) - 1)

    h, w = gray_image.shape
    colored = viridis_colors[normalized.flatten()].reshape(h, w, 3)

    return colored.astype(np.uint8)


def spectrogram_to_base64(image: Image.Image):
    """Convert PIL Image to base64 string."""
    buffer = io.BytesIO()
    image.save(buffer, format='PNG')
    buffer.seek(0)
    return base64.b64encode(buffer.read()).decode('utf-8')


def waveform_to_base64_png(audio: np.ndarray, sr: int = SAMPLE_RATE, width: int = 900, height: int = 160):
    """Convert waveform to base64 PNG for display."""
    import matplotlib
    matplotlib.use('Agg')
    import matplotlib.pyplot as plt

    duration = len(audio) / sr
    time = np.linspace(0, duration, len(audio))

    fig, ax = plt.subplots(figsize=(width / 100, height / 100), dpi=100)
    ax.plot(time, audio, color='#7B4DFF', linewidth=0.8)
    ax.set_xlim(0, duration)
    ax.set_ylim(-1, 1)
    ax.axis('off')
    fig.patch.set_alpha(0)
    ax.set_facecolor('none')

    buffer = io.BytesIO()
    plt.savefig(buffer, format='png', bbox_inches='tight', pad_inches=0, transparent=True)
    buffer.seek(0)
    b64 = base64.b64encode(buffer.read()).decode('utf-8')
    plt.close(fig)
    return b64
