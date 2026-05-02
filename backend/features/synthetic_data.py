"""
Synthetic audio data generation for training.
Generates audio samples with emotion-specific acoustic characteristics.

V2: Dramatically improved realism with wider parameter separation,
complex prosody, data augmentation, and voiced/unvoiced modeling.
"""

import numpy as np
import os
from scipy import signal as sp_signal

from features.audio_features import (
    SAMPLE_RATE, DURATION, EMOTIONS, extract_features_for_rf,
    generate_mel_spectrogram_image
)


# ============================================================
# Emotion acoustic characteristics — WIDE separation for clarity
# ============================================================
EMOTION_PARAMS = {
    'happy': {
        'pitch_mean': 280,       # High pitch
        'pitch_std': 50,         # High variability
        'pitch_range': (200, 400),
        'energy_mean': 0.75,     # Loud
        'energy_std': 0.2,
        'speaking_rate': 1.4,    # Fast
        'jitter': 0.025,
        'shimmer': 0.04,
        'formants': [700, 1800, 2800],
        'formant_bw': [80, 100, 120],
        'hnr': 20,               # High harmonic-to-noise (clear voice)
        'voiced_ratio': 0.85,
        'pause_ratio': 0.05,
        'pitch_slope': 0.3,      # Rising intonation
        'energy_attack': 'fast',
        'vibrato_rate': 6.0,
        'vibrato_depth': 8,
    },
    'sad': {
        'pitch_mean': 140,       # Low pitch
        'pitch_std': 12,         # Very monotone
        'pitch_range': (100, 180),
        'energy_mean': 0.2,      # Quiet
        'energy_std': 0.05,
        'speaking_rate': 0.6,    # Very slow
        'jitter': 0.008,
        'shimmer': 0.02,
        'formants': [350, 1100, 2000],
        'formant_bw': [120, 140, 160],
        'hnr': 12,               # Breathy
        'voiced_ratio': 0.65,
        'pause_ratio': 0.2,      # Many pauses
        'pitch_slope': -0.2,     # Falling intonation
        'energy_attack': 'slow',
        'vibrato_rate': 0,
        'vibrato_depth': 0,
    },
    'angry': {
        'pitch_mean': 300,       # Very high
        'pitch_std': 70,         # Very variable
        'pitch_range': (180, 450),
        'energy_mean': 0.9,      # Very loud
        'energy_std': 0.25,
        'speaking_rate': 1.6,    # Very fast
        'jitter': 0.045,         # Rough voice
        'shimmer': 0.06,
        'formants': [750, 1900, 3000],
        'formant_bw': [60, 80, 100],
        'hnr': 8,                # Harsh/rough
        'voiced_ratio': 0.9,
        'pause_ratio': 0.03,
        'pitch_slope': 0.1,
        'energy_attack': 'sharp',
        'vibrato_rate': 0,
        'vibrato_depth': 0,
    },
    'neutral': {
        'pitch_mean': 180,       # Medium
        'pitch_std': 20,         # Moderate variation
        'pitch_range': (140, 220),
        'energy_mean': 0.4,
        'energy_std': 0.08,
        'speaking_rate': 1.0,
        'jitter': 0.012,
        'shimmer': 0.02,
        'formants': [500, 1500, 2500],
        'formant_bw': [90, 110, 130],
        'hnr': 18,
        'voiced_ratio': 0.75,
        'pause_ratio': 0.1,
        'pitch_slope': 0.0,
        'energy_attack': 'medium',
        'vibrato_rate': 0,
        'vibrato_depth': 0,
    },
}


def generate_pitch_contour(params, length, sr, duration):
    """Generate a realistic pitch contour with emotion-specific prosody."""
    t = np.linspace(0, duration, length)
    base = params['pitch_mean']

    # Sentence-level intonation (declination or rise)
    slope = params['pitch_slope']
    sentence_contour = base + slope * (t / duration - 0.5) * base * 0.3

    # Phrase-level variations (2-4 phrases per utterance)
    n_phrases = max(2, int(duration * 0.8))
    phrase_contour = np.zeros(length)
    for p in range(n_phrases):
        center = (p + 0.5) / n_phrases
        width = 1.0 / n_phrases * 0.8
        phrase_contour += np.exp(-0.5 * ((t / duration - center) / width) ** 2) * np.random.randn() * params['pitch_std'] * 0.5

    # Syllable-level micro-prosody
    syllable_rate = params['speaking_rate'] * 4
    micro = np.sin(2 * np.pi * syllable_rate * t) * params['pitch_std'] * 0.3

    # Jitter (cycle-to-cycle variation)
    jitter_noise = np.cumsum(np.random.randn(length) * params['jitter'] * base * 0.02)
    # Smooth jitter
    kernel_size = max(1, int(sr * 0.005))
    jitter_noise = np.convolve(jitter_noise, np.ones(kernel_size) / kernel_size, mode='same')

    # Vibrato (for happy)
    vibrato = np.zeros(length)
    if params['vibrato_rate'] > 0:
        vibrato = np.sin(2 * np.pi * params['vibrato_rate'] * t) * params['vibrato_depth']

    contour = sentence_contour + phrase_contour + micro + jitter_noise + vibrato
    contour = np.clip(contour, params['pitch_range'][0], params['pitch_range'][1])

    return contour


def generate_energy_envelope(params, length, sr, duration):
    """Generate energy envelope with emotion-specific dynamics."""
    t = np.linspace(0, duration, length)

    # Base energy
    env = np.ones(length) * params['energy_mean']

    # Syllable-level amplitude modulation
    syllable_rate = params['speaking_rate'] * 4
    syllable_mod = 0.3 + 0.7 * np.abs(np.sin(2 * np.pi * syllable_rate * t))
    env *= syllable_mod

    # Shimmer (amplitude perturbation)
    shimmer_noise = 1.0 + np.random.randn(length) * params['shimmer']
    kernel = max(1, int(sr * 0.003))
    shimmer_noise = np.convolve(shimmer_noise, np.ones(kernel) / kernel, mode='same')
    env *= shimmer_noise

    # Insert pauses
    pause_ratio = params['pause_ratio']
    n_pauses = max(1, int(duration * pause_ratio * 3))
    for _ in range(n_pauses):
        pause_center = np.random.uniform(0.1, 0.9) * length
        pause_width = int(np.random.uniform(0.05, 0.15) * sr)
        start = max(0, int(pause_center - pause_width / 2))
        end = min(length, int(pause_center + pause_width / 2))
        # Smooth fade in/out
        fade_len = min(int(0.01 * sr), (end - start) // 4)
        env[start:end] *= 0.02
        if fade_len > 0 and start + fade_len < end:
            env[start:start + fade_len] *= np.linspace(1.0, 0.02, fade_len)
            env[end - fade_len:end] *= np.linspace(0.02, 1.0, fade_len)

    # Attack shaping
    attack_time = {'fast': 0.02, 'medium': 0.05, 'slow': 0.15, 'sharp': 0.01}
    at = attack_time.get(params['energy_attack'], 0.05)
    attack_samples = int(at * sr)
    if attack_samples > 0 and attack_samples < length:
        env[:attack_samples] *= np.linspace(0, 1, attack_samples)

    # Fade out
    fade_samples = int(0.05 * sr)
    if fade_samples > 0 and fade_samples < length:
        env[-fade_samples:] *= np.linspace(1, 0, fade_samples)

    # Add random variation
    env += np.random.randn(length) * params['energy_std'] * 0.3
    env = np.clip(env, 0.01, 1.0)

    # Smooth
    smooth_kernel = max(1, int(sr * 0.01))
    env = np.convolve(env, np.ones(smooth_kernel) / smooth_kernel, mode='same')

    return env


def generate_voiced_signal(pitch_contour, length, sr, params):
    """Generate a voiced speech signal with harmonics."""
    # Instantaneous phase from pitch contour
    phase = 2 * np.pi * np.cumsum(pitch_contour) / sr

    # Glottal pulse approximation (richer than pure sine)
    signal = np.zeros(length)

    # Fundamental
    signal += np.sin(phase) * 1.0

    # Harmonics with natural roll-off
    n_harmonics = 8
    for h in range(2, n_harmonics + 1):
        harmonic_amp = 1.0 / (h ** 1.2)  # Natural spectral tilt
        signal += np.sin(h * phase) * harmonic_amp

    # Add slight noise for breathiness based on HNR
    hnr_linear = 10 ** (params['hnr'] / 10)
    noise_amp = 1.0 / (1.0 + hnr_linear)
    aspiration_noise = np.random.randn(length) * noise_amp * 0.5
    signal += aspiration_noise

    return signal


def apply_formant_filter(signal, formants, bandwidths, sr):
    """Apply formant resonance filters to shape the spectral envelope."""
    filtered = np.zeros_like(signal)

    for freq, bw in zip(formants, bandwidths):
        # Create bandpass filter for each formant
        low = max((freq - bw), 20) / (sr / 2)
        high = min((freq + bw), sr / 2 - 10) / (sr / 2)
        if low >= high or high >= 1.0 or low <= 0:
            continue
        try:
            b, a = sp_signal.butter(3, [low, high], btype='band')
            formant_signal = sp_signal.lfilter(b, a, signal)
            filtered += formant_signal
        except Exception:
            continue

    # Mix original with formant-filtered
    if np.max(np.abs(filtered)) > 0:
        filtered = filtered / np.max(np.abs(filtered))
        return 0.3 * signal + 0.7 * filtered
    return signal


def generate_speech_like_signal(emotion: str, duration: float = DURATION, sr: int = SAMPLE_RATE):
    """Generate a synthetic speech-like signal with emotion-specific characteristics."""
    params = EMOTION_PARAMS[emotion]
    length = int(sr * duration)
    t = np.linspace(0, duration, length)

    # 1. Generate pitch contour
    pitch_contour = generate_pitch_contour(params, length, sr, duration)

    # 2. Generate voiced source signal
    voiced = generate_voiced_signal(pitch_contour, length, sr, params)

    # 3. Generate unvoiced segments (fricatives/stops)
    unvoiced = np.random.randn(length) * 0.3
    # Shape unvoiced with high-pass filter
    try:
        b_hp, a_hp = sp_signal.butter(4, 2000 / (sr / 2), btype='high')
        unvoiced = sp_signal.lfilter(b_hp, a_hp, unvoiced)
    except Exception:
        pass

    # 4. Create voiced/unvoiced mask
    voiced_ratio = params['voiced_ratio']
    # Create segments of voiced and unvoiced
    segment_len = int(sr * 0.08)  # ~80ms segments
    n_segments = length // segment_len + 1
    vu_mask = np.zeros(length)
    for seg in range(n_segments):
        start = seg * segment_len
        end = min(start + segment_len, length)
        if np.random.random() < voiced_ratio:
            vu_mask[start:end] = 1.0
        else:
            vu_mask[start:end] = 0.0

    # Smooth the mask transitions
    smooth_k = max(1, int(sr * 0.005))
    vu_mask = np.convolve(vu_mask, np.ones(smooth_k) / smooth_k, mode='same')
    vu_mask = np.clip(vu_mask, 0, 1)

    # Mix voiced and unvoiced
    signal_out = voiced * vu_mask + unvoiced * (1 - vu_mask)

    # 5. Apply formant filtering
    # Add random variation to formants for naturalness
    varied_formants = [f + np.random.randn() * 30 for f in params['formants']]
    varied_bw = [bw + np.random.randn() * 10 for bw in params['formant_bw']]
    signal_out = apply_formant_filter(signal_out, varied_formants, varied_bw, sr)

    # 6. Apply energy envelope
    energy_env = generate_energy_envelope(params, length, sr, duration)
    signal_out = signal_out * energy_env

    # 7. Add background noise (realistic room noise)
    noise_level = 0.015
    if emotion == 'angry':
        noise_level = 0.03  # More noisy for angry
    elif emotion == 'sad':
        noise_level = 0.01  # Quieter background
    bg_noise = np.random.randn(length) * noise_level
    signal_out += bg_noise

    # 8. Normalize
    max_amp = np.max(np.abs(signal_out))
    if max_amp > 0:
        signal_out = signal_out / max_amp * 0.8

    return signal_out.astype(np.float32)


# ============================================================
# Data Augmentation
# ============================================================

def augment_pitch_shift(audio, sr, semitones):
    """Shift pitch by resampling."""
    factor = 2 ** (semitones / 12.0)
    indices = np.round(np.arange(0, len(audio), factor)).astype(int)
    indices = indices[indices < len(audio)]
    shifted = audio[indices]
    # Resize back to original length
    if len(shifted) != len(audio):
        shifted = np.interp(
            np.linspace(0, 1, len(audio)),
            np.linspace(0, 1, len(shifted)),
            shifted
        )
    return shifted.astype(np.float32)


def augment_speed(audio, factor):
    """Change speed without pitch change (simple resampling)."""
    indices = np.round(np.arange(0, len(audio), factor)).astype(int)
    indices = indices[indices < len(audio)]
    stretched = audio[indices]
    # Resize to original length
    if len(stretched) != len(audio):
        stretched = np.interp(
            np.linspace(0, 1, len(audio)),
            np.linspace(0, 1, len(stretched)),
            stretched
        )
    return stretched.astype(np.float32)


def augment_add_noise(audio, noise_level=0.02):
    """Add Gaussian noise."""
    noise = np.random.randn(len(audio)) * noise_level
    return (audio + noise).astype(np.float32)


def augment_gain(audio, gain_db):
    """Apply gain in dB."""
    gain = 10 ** (gain_db / 20.0)
    result = audio * gain
    max_amp = np.max(np.abs(result))
    if max_amp > 1.0:
        result = result / max_amp
    return result.astype(np.float32)


def apply_random_augmentation(audio, sr):
    """Apply a random augmentation to the audio."""
    aug_type = np.random.choice(['pitch', 'speed', 'noise', 'gain', 'none'], p=[0.2, 0.2, 0.2, 0.2, 0.2])

    if aug_type == 'pitch':
        semitones = np.random.uniform(-2, 2)
        return augment_pitch_shift(audio, sr, semitones)
    elif aug_type == 'speed':
        factor = np.random.uniform(0.85, 1.15)
        return augment_speed(audio, factor)
    elif aug_type == 'noise':
        level = np.random.uniform(0.005, 0.03)
        return augment_add_noise(audio, level)
    elif aug_type == 'gain':
        db = np.random.uniform(-6, 6)
        return augment_gain(audio, db)
    else:
        return audio


# ============================================================
# Dataset Generation
# ============================================================

def generate_training_dataset(n_samples_per_class: int = 500, output_dir: str = './data/synthetic'):
    """Generate a complete synthetic training dataset with augmentation."""
    os.makedirs(output_dir, exist_ok=True)
    os.makedirs(os.path.join(output_dir, 'spectrograms'), exist_ok=True)

    rf_features = []
    rf_labels = []
    cnn_data = []

    total = n_samples_per_class * len(EMOTIONS)
    print(f"Generating {total} synthetic audio samples...")

    for emotion_idx, emotion in enumerate(EMOTIONS):
        print(f"  Generating {n_samples_per_class} '{emotion}' samples...")

        for i in range(n_samples_per_class):
            # Use varied seed for reproducibility but diversity
            np.random.seed(emotion_idx * 100000 + i)

            # Create parameter variations for this sample
            base_params = EMOTION_PARAMS[emotion].copy()
            varied = base_params.copy()

            # Random parameter perturbation (within emotion-specific range)
            varied['pitch_mean'] = base_params['pitch_mean'] + np.random.randn() * base_params['pitch_std'] * 0.5
            varied['energy_mean'] = np.clip(base_params['energy_mean'] + np.random.randn() * 0.08, 0.05, 1.0)
            varied['speaking_rate'] = np.clip(base_params['speaking_rate'] + np.random.randn() * 0.12, 0.3, 2.0)
            varied['jitter'] = np.clip(base_params['jitter'] + np.random.randn() * 0.005, 0.001, 0.06)
            varied['shimmer'] = np.clip(base_params['shimmer'] + np.random.randn() * 0.01, 0.005, 0.08)
            varied['hnr'] = np.clip(base_params['hnr'] + np.random.randn() * 2, 3, 30)
            varied['voiced_ratio'] = np.clip(base_params['voiced_ratio'] + np.random.randn() * 0.05, 0.4, 0.98)
            varied['pause_ratio'] = np.clip(base_params['pause_ratio'] + np.random.randn() * 0.03, 0.0, 0.3)
            varied['formants'] = [f + np.random.randn() * 40 for f in base_params['formants']]
            varied['formant_bw'] = [bw + np.random.randn() * 15 for bw in base_params['formant_bw']]

            # Temporarily set varied params
            original = EMOTION_PARAMS[emotion].copy()
            EMOTION_PARAMS[emotion].update(varied)

            # Generate base audio
            audio = generate_speech_like_signal(emotion)

            # Restore original params
            EMOTION_PARAMS[emotion].update(original)

            # Apply random augmentation to ~60% of samples
            if np.random.random() < 0.6:
                audio = apply_random_augmentation(audio, SAMPLE_RATE)

            # Ensure correct length
            target_len = int(SAMPLE_RATE * DURATION)
            if len(audio) > target_len:
                audio = audio[:target_len]
            elif len(audio) < target_len:
                audio = np.pad(audio, (0, target_len - len(audio)), mode='constant')

            # Extract RF features
            features = extract_features_for_rf(audio)
            rf_features.append(features)
            rf_labels.append(emotion_idx)

            # Generate spectrogram for CNN
            spec_image = generate_mel_spectrogram_image(audio)
            spec_path = os.path.join(output_dir, 'spectrograms', f'{emotion}_{i:04d}.png')
            spec_image.save(spec_path)
            cnn_data.append((spec_path, emotion_idx))

            if (i + 1) % 50 == 0:
                print(f"    ...{i + 1}/{n_samples_per_class}")

    print(f"Dataset generation complete!")
    print(f"  RF features: {len(rf_features)} samples x {len(rf_features[0])} features")
    print(f"  CNN spectrograms: {len(cnn_data)} images")

    return np.array(rf_features), np.array(rf_labels), cnn_data


if __name__ == '__main__':
    print("Testing synthetic data generation...")
    for emotion in EMOTIONS:
        audio = generate_speech_like_signal(emotion, duration=3.0)
        print(f"  {emotion}: mean={audio.mean():.4f}, std={audio.std():.4f}, "
              f"max={np.abs(audio).max():.4f}, energy={np.sqrt(np.mean(audio**2)):.4f}")
