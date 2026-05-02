"""
Random Forest model for Speech Emotion Recognition.
Trained on MFCC features extracted from audio.
"""

import numpy as np
import pickle
import os
from sklearn.ensemble import RandomForestClassifier
from sklearn.preprocessing import StandardScaler
from sklearn.model_selection import train_test_split
from sklearn.metrics import accuracy_score, precision_score, recall_score, f1_score, confusion_matrix

import sys
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from features.audio_features import EMOTIONS


class RandomForestSERModel:
    """
    Random Forest Speech Emotion Recognition Model.
    
    Why this architecture?
    Unlike deep learning (CNNs), classical machine learning models like Random Forest cannot easily learn from raw audio images.
    Instead, we manually extract 130 statistical audio features (MFCCs, Chroma, Spectral Contrast, Zero Crossing Rate) 
    using the librosa library, and pass them as a flattened array into this decision-tree-based classifier.
    This provides a strong baseline model that requires less compute power than a CNN.
    """

    def __init__(self, n_estimators: int = 500, max_depth: int = None, random_state: int = 42):
        self.n_estimators = n_estimators
        self.max_depth = max_depth
        self.random_state = random_state
        self.model = None
        self.scaler = StandardScaler()
        self.is_trained = False
        self.metrics = {}

    def train(self, X: np.ndarray, y: np.ndarray):
        """Train the Random Forest model."""
        print("Training Random Forest model...")
        print(f"  Features shape: {X.shape}")
        print(f"  Labels shape: {y.shape}")

        # Split data
        X_train, X_test, y_train, y_test = train_test_split(
            X, y, test_size=0.2, random_state=self.random_state, stratify=y
        )

        # Normalize features
        X_train_scaled = self.scaler.fit_transform(X_train)
        X_test_scaled = self.scaler.transform(X_test)

        # Train model — stronger ensemble with no depth cap
        self.model = RandomForestClassifier(
            n_estimators=self.n_estimators,
            max_depth=self.max_depth,
            min_samples_split=5,
            min_samples_leaf=2,
            max_features='sqrt',
            random_state=self.random_state,
            n_jobs=-1,
            class_weight='balanced'
        )
        self.model.fit(X_train_scaled, y_train)

        # Evaluate
        y_pred = self.model.predict(X_test_scaled)
        y_prob = self.model.predict_proba(X_test_scaled)

        self.metrics = {
            'accuracy': float(accuracy_score(y_test, y_pred)),
            'precision': float(precision_score(y_test, y_pred, average='weighted', zero_division=0)),
            'recall': float(recall_score(y_test, y_pred, average='weighted', zero_division=0)),
            'f1_score': float(f1_score(y_test, y_pred, average='weighted', zero_division=0)),
            'confusion_matrix': confusion_matrix(y_test, y_pred).tolist(),
            'per_class': {}
        }

        # Per-class metrics
        for i, emotion in enumerate(EMOTIONS):
            class_mask = y_test == i
            if np.sum(class_mask) > 0:
                class_pred = (y_pred[class_mask] == i).sum() / class_mask.sum()
            else:
                class_pred = 0.0

            self.metrics['per_class'][emotion] = {
                'accuracy': float(class_pred),
                'precision': float(precision_score(y_test == i, y_pred == i, zero_division=0)),
                'recall': float(recall_score(y_test == i, y_pred == i, zero_division=0)),
                'f1': float(f1_score(y_test == i, y_pred == i, zero_division=0)),
            }

        self.is_trained = True

        print(f"  Accuracy: {self.metrics['accuracy']:.4f}")
        print(f"  Precision: {self.metrics['precision']:.4f}")
        print(f"  Recall: {self.metrics['recall']:.4f}")
        print(f"  F1-Score: {self.metrics['f1_score']:.4f}")

        return self.metrics

    def predict(self, features: np.ndarray):
        """
        Predicts the emotion of a given audio file.
        
        Process:
        1. Scales the extracted features using the same StandardScaler used during training.
        2. Passes the scaled features to the Random Forest model.
        3. Returns the predicted emotion string and a dictionary of confidence probabilities for each emotion class.
        """
        if not self.is_trained:
            raise ValueError("Model not trained. Call train() first.")

        # Normalize
        features_scaled = self.scaler.transform(features.reshape(1, -1))

        # Predict
        prediction = self.model.predict(features_scaled)[0]
        probabilities = self.model.predict_proba(features_scaled)[0]

        return {
            'emotion': EMOTIONS[prediction],
            'emotion_index': int(prediction),
            'confidence': float(probabilities[prediction]),
            'all_probabilities': {
                emotion: float(prob) for emotion, prob in zip(EMOTIONS, probabilities)
            }
        }

    def save(self, model_path: str, scaler_path: str):
        """Save model and scaler."""
        os.makedirs(os.path.dirname(model_path), exist_ok=True)
        with open(model_path, 'wb') as f:
            pickle.dump(self.model, f)
        with open(scaler_path, 'wb') as f:
            pickle.dump(self.scaler, f)
        print(f"Model saved to {model_path}")
        print(f"Scaler saved to {scaler_path}")

    def load(self, model_path: str, scaler_path: str):
        """Load model and scaler."""
        with open(model_path, 'rb') as f:
            self.model = pickle.load(f)
        with open(scaler_path, 'rb') as f:
            self.scaler = pickle.load(f)
        self.is_trained = True
        print(f"Model loaded from {model_path}")

    def get_feature_importance(self):
        """Get feature importance scores."""
        if not self.is_trained:
            return None
        return self.model.feature_importances_.tolist()


def train_rf_model(features: np.ndarray, labels: np.ndarray, output_dir: str = './models'):
    """Train and save Random Forest model."""
    model = RandomForestSERModel()
    metrics = model.train(features, labels)
    model.save(
        os.path.join(output_dir, 'rf_model.pkl'),
        os.path.join(output_dir, 'scaler.pkl')
    )
    return model, metrics


if __name__ == '__main__':
    from features.synthetic_data import generate_training_dataset

    # Generate data
    rf_features, rf_labels, _ = generate_training_dataset(n_samples_per_class=200)

    # Train
    model, metrics = train_rf_model(rf_features, rf_labels)

    # Test prediction
    test_pred = model.predict(rf_features[0])
    print(f"\nTest prediction: {test_pred}")
