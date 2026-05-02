#!/usr/bin/env python3
"""
Training script for both Random Forest and CNN models.
Generates synthetic data and trains the complete dual-model system.
"""

import os
import sys
import json
import numpy as np
from pathlib import Path

# Add parent directory to path
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from features.synthetic_data import generate_training_dataset
from models.rf_model import RandomForestSERModel
from models.cnn_model import CNNSERModel

BACKEND_DIR = Path(__file__).resolve().parent
PROJECT_ROOT = BACKEND_DIR.parent
DEFAULT_OUTPUT_DIR = str(BACKEND_DIR / 'models')
DEFAULT_DATA_DIR = str(PROJECT_ROOT / 'data' / 'synthetic')

def train_all_models(output_dir: str = DEFAULT_OUTPUT_DIR, data_dir: str = DEFAULT_DATA_DIR,
                     n_samples: int = 500, cnn_epochs: int = 50):
    """Train both RF and CNN models."""

    print("=" * 60)
    print("EmoVoice AI - Model Training Pipeline")
    print("=" * 60)

    # Create directories
    os.makedirs(output_dir, exist_ok=True)
    os.makedirs(data_dir, exist_ok=True)

    # Step 1: Generate synthetic training data
    print("\n[1/4] Generating synthetic training data...")
    rf_features, rf_labels, cnn_data = generate_training_dataset(
        n_samples_per_class=n_samples,
        output_dir=data_dir
    )

    # Step 2: Train Random Forest
    print("\n[2/4] Training Random Forest model...")
    rf_model = RandomForestSERModel(n_estimators=200, max_depth=20)
    rf_metrics = rf_model.train(rf_features, rf_labels)
    rf_model.save(
        os.path.join(output_dir, 'rf_model.pkl'),
        os.path.join(output_dir, 'scaler.pkl')
    )

    # Step 3: Train CNN
    print("\n[3/4] Training CNN model...")
    cnn_model = CNNSERModel()
    cnn_metrics = cnn_model.train(cnn_data, epochs=cnn_epochs, batch_size=32, lr=0.0008)
    cnn_model.save(os.path.join(output_dir, 'cnn_model.pt'))

    # Step 4: Save metrics
    print("\n[4/4] Saving metrics...")
    all_metrics = {
        'cnn': cnn_metrics,
        'rf': rf_metrics
    }
    metrics_path = os.path.join(output_dir, 'metrics.json')
    with open(metrics_path, 'w') as f:
        json.dump(all_metrics, f, indent=2)

    print(f"\nMetrics saved to {metrics_path}")

    # Print comparison
    print("\n" + "=" * 60)
    print("MODEL COMPARISON")
    print("=" * 60)
    print(f"{'Metric':<15} {'CNN':>10} {'RF':>10} {'Delta':>10}")
    print("-" * 45)
    for metric in ['accuracy', 'precision', 'recall', 'f1_score']:
        cnn_val = cnn_metrics[metric]
        rf_val = rf_metrics[metric]
        delta = cnn_val - rf_val
        print(f"{metric:<15} {cnn_val:>10.4f} {rf_val:>10.4f} {delta:>+10.4f}")

    print("\n" + "=" * 60)
    print("Training complete! Models saved to:", output_dir)
    print("=" * 60)

    return all_metrics


if __name__ == '__main__':
    import argparse
    parser = argparse.ArgumentParser(description='Train EmoVoice AI models')
    parser.add_argument('--output-dir', default=DEFAULT_OUTPUT_DIR, help='Output directory for models')
    parser.add_argument('--data-dir', default=DEFAULT_DATA_DIR, help='Data directory')
    parser.add_argument('--n-samples', type=int, default=200, help='Samples per class')
    parser.add_argument('--cnn-epochs', type=int, default=30, help='CNN training epochs')
    parser.add_argument('--quick', action='store_true', help='Quick training with fewer samples')

    args = parser.parse_args()

    if args.quick:
        print("Quick mode: Using fewer samples and epochs")
        train_all_models(
            output_dir=args.output_dir,
            data_dir=args.data_dir,
            n_samples=200,
            cnn_epochs=25
        )
    else:
        train_all_models(
            output_dir=args.output_dir,
            data_dir=args.data_dir,
            n_samples=args.n_samples,
            cnn_epochs=args.cnn_epochs
        )
