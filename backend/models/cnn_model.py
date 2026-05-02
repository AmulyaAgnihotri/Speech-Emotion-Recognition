"""
CNN model for Speech Emotion Recognition using PyTorch.
Trained on Mel Spectrogram images.
"""

import numpy as np
import torch
import torch.nn as nn
import torch.optim as optim
from torch.utils.data import Dataset, DataLoader
from torchvision import transforms
from PIL import Image
import os

import sys
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from features.audio_features import EMOTIONS


# CNN Architecture
class EmotionCNN(nn.Module):
    """Convolutional Neural Network for emotion recognition from spectrograms."""

    def __init__(self, num_classes: int = 4, input_channels: int = 3):
        super(EmotionCNN, self).__init__()

        self.conv1 = nn.Sequential(
            nn.Conv2d(input_channels, 32, kernel_size=3, padding=1),
            nn.BatchNorm2d(32),
            nn.ReLU(inplace=True),
            nn.MaxPool2d(kernel_size=2, stride=2),
            nn.Dropout2d(0.25)
        )

        self.conv2 = nn.Sequential(
            nn.Conv2d(32, 64, kernel_size=3, padding=1),
            nn.BatchNorm2d(64),
            nn.ReLU(inplace=True),
            nn.MaxPool2d(kernel_size=2, stride=2),
            nn.Dropout2d(0.25)
        )

        self.conv3 = nn.Sequential(
            nn.Conv2d(64, 128, kernel_size=3, padding=1),
            nn.BatchNorm2d(128),
            nn.ReLU(inplace=True),
            nn.MaxPool2d(kernel_size=2, stride=2),
            nn.Dropout2d(0.25)
        )

        self.conv4 = nn.Sequential(
            nn.Conv2d(128, 256, kernel_size=3, padding=1),
            nn.BatchNorm2d(256),
            nn.ReLU(inplace=True),
            nn.AdaptiveAvgPool2d((4, 4)),
            nn.Dropout2d(0.25)
        )

        self.fc = nn.Sequential(
            nn.Flatten(),
            nn.Linear(256 * 4 * 4, 512),
            nn.ReLU(inplace=True),
            nn.Dropout(0.5),
            nn.Linear(512, 256),
            nn.ReLU(inplace=True),
            nn.Dropout(0.3),
            nn.Linear(256, num_classes)
        )

    def forward(self, x):
        """
        Forward pass through the network.
        x: Input tensor of shape (batch_size, 3, 128, 128) representing the RGB spectrogram image.
        """
        # Pass through 4 convolutional blocks to extract hierarchical features
        # Low-level features (edges, textures) -> High-level features (phonemes, emotion patterns)
        x = self.conv1(x)
        x = self.conv2(x)
        x = self.conv3(x)
        x = self.conv4(x)
        
        # Flatten the 2D spatial maps into a 1D vector for the fully connected layers
        x = x.view(x.size(0), -1)
        
        # Pass through dense layers to make final classification decision
        x = self.fc(x)
        return x


class SpectrogramDataset(Dataset):
    """Dataset for spectrogram images."""

    def __init__(self, data_list, transform=None, augment=False):
        self.data = data_list
        if transform:
            self.transform = transform
        elif augment:
            self.transform = transforms.Compose([
                transforms.Resize((128, 128)),
                transforms.RandomHorizontalFlip(p=0.3),
                transforms.RandomAffine(degrees=0, translate=(0.05, 0.05)),
                transforms.ColorJitter(brightness=0.2, contrast=0.2),
                transforms.ToTensor(),
                transforms.Normalize(mean=[0.485, 0.456, 0.406],
                                   std=[0.229, 0.224, 0.225]),
                transforms.RandomErasing(p=0.2, scale=(0.02, 0.15)),
            ])
        else:
            self.transform = transforms.Compose([
                transforms.Resize((128, 128)),
                transforms.ToTensor(),
                transforms.Normalize(mean=[0.485, 0.456, 0.406],
                                   std=[0.229, 0.224, 0.225])
            ])

    def __len__(self):
        return len(self.data)

    def __getitem__(self, idx):
        img_path, label = self.data[idx]
        image = Image.open(img_path).convert('RGB')
        image = self.transform(image)
        return image, label


class CNNSERModel:
    """CNN Speech Emotion Recognition Model."""

    def __init__(self, num_classes: int = 4, device: str = None):
        self.num_classes = num_classes
        self.device = device or ('cuda' if torch.cuda.is_available() else 'cpu')
        self.model = EmotionCNN(num_classes=num_classes).to(self.device)
        self.is_trained = False
        self.metrics = {}
        self.classes = EMOTIONS

    def train(self, cnn_data, epochs: int = 50, batch_size: int = 32, lr: float = 0.001):
        """Train the CNN model."""
        print("Training CNN model...")
        print(f"  Device: {self.device}")
        print(f"  Samples: {len(cnn_data)}")

        np.random.shuffle(cnn_data)
        split_idx = int(len(cnn_data) * 0.8)
        train_data = cnn_data[:split_idx]
        test_data = cnn_data[split_idx:]

        # Use data augmentation for training, no augmentation for validation
        train_dataset = SpectrogramDataset(train_data, augment=True)
        test_dataset = SpectrogramDataset(test_data, augment=False)

        train_loader = DataLoader(train_dataset, batch_size=batch_size, shuffle=True, num_workers=0)
        test_loader = DataLoader(test_dataset, batch_size=batch_size, shuffle=False, num_workers=0)

        # Label smoothing helps prevent overconfident wrong predictions
        criterion = nn.CrossEntropyLoss(label_smoothing=0.1)
        optimizer = optim.Adam(self.model.parameters(), lr=lr, weight_decay=1e-4)
        scheduler = optim.lr_scheduler.CosineAnnealingWarmRestarts(optimizer, T_0=10, T_mult=2)

        best_val_acc = 0.0
        best_model_state = None
        patience = 15
        patience_counter = 0

        for epoch in range(epochs):
            self.model.train()
            train_loss = 0.0
            train_correct = 0
            train_total = 0

            for images, labels in train_loader:
                images, labels = images.to(self.device), labels.to(self.device)

                optimizer.zero_grad()
                outputs = self.model(images)
                loss = criterion(outputs, labels)
                loss.backward()
                optimizer.step()

                train_loss += loss.item()
                _, predicted = torch.max(outputs.data, 1)
                train_total += labels.size(0)
                train_correct += (predicted == labels).sum().item()

            train_loss /= len(train_loader)
            train_acc = train_correct / train_total

            self.model.eval()
            val_loss = 0.0
            val_correct = 0
            val_total = 0
            all_preds = []
            all_labels = []

            with torch.no_grad():
                for images, labels in test_loader:
                    images, labels = images.to(self.device), labels.to(self.device)
                    outputs = self.model(images)
                    loss = criterion(outputs, labels)

                    val_loss += loss.item()
                    _, predicted = torch.max(outputs.data, 1)
                    val_total += labels.size(0)
                    val_correct += (predicted == labels).sum().item()

                    all_preds.extend(predicted.cpu().numpy())
                    all_labels.extend(labels.cpu().numpy())

            val_loss /= len(test_loader)
            val_acc = val_correct / val_total

            scheduler.step(epoch)

            # Early stopping with best model saving
            if val_acc > best_val_acc:
                best_val_acc = val_acc
                best_model_state = {k: v.clone() for k, v in self.model.state_dict().items()}
                patience_counter = 0
            else:
                patience_counter += 1

            if (epoch + 1) % 5 == 0 or epoch == 0:
                print(f"  Epoch [{epoch+1}/{epochs}] Train Loss: {train_loss:.4f}, "
                      f"Train Acc: {train_acc:.4f}, Val Loss: {val_loss:.4f}, Val Acc: {val_acc:.4f}")

            if patience_counter >= patience:
                print(f"  Early stopping at epoch {epoch+1} (best val acc: {best_val_acc:.4f})")
                break

        # Restore best model
        if best_model_state is not None:
            self.model.load_state_dict(best_model_state)
            print(f"  Restored best model with val acc: {best_val_acc:.4f}")
        from sklearn.metrics import accuracy_score, precision_score, recall_score, f1_score, confusion_matrix

        all_preds = np.array(all_preds)
        all_labels = np.array(all_labels)

        self.metrics = {
            'accuracy': float(accuracy_score(all_labels, all_preds)),
            'precision': float(precision_score(all_labels, all_preds, average='weighted', zero_division=0)),
            'recall': float(recall_score(all_labels, all_preds, average='weighted', zero_division=0)),
            'f1_score': float(f1_score(all_labels, all_preds, average='weighted', zero_division=0)),
            'confusion_matrix': confusion_matrix(all_labels, all_preds).tolist(),
            'per_class': {}
        }

        for i, emotion in enumerate(EMOTIONS):
            class_mask = all_labels == i
            class_acc = (all_preds[class_mask] == i).sum() / class_mask.sum() if np.sum(class_mask) > 0 else 0.0

            self.metrics['per_class'][emotion] = {
                'accuracy': float(class_acc),
                'precision': float(precision_score(all_labels == i, all_preds == i, zero_division=0)),
                'recall': float(recall_score(all_labels == i, all_preds == i, zero_division=0)),
                'f1': float(f1_score(all_labels == i, all_preds == i, zero_division=0)),
            }

        self.is_trained = True

        print(f"\nFinal CNN Metrics:")
        print(f"  Accuracy: {self.metrics['accuracy']:.4f}")
        print(f"  Precision: {self.metrics['precision']:.4f}")
        print(f"  Recall: {self.metrics['recall']:.4f}")
        print(f"  F1-Score: {self.metrics['f1_score']:.4f}")

        return self.metrics

    def predict(self, image: Image.Image):
        """Predict emotion from spectrogram image."""
        if not self.is_trained:
            raise ValueError("Model not trained. Call train() first.")

        transform = transforms.Compose([
            transforms.Resize((128, 128)),
            transforms.ToTensor(),
            transforms.Normalize(mean=[0.485, 0.456, 0.406],
                               std=[0.229, 0.224, 0.225])
        ])

        image_tensor = transform(image.convert('RGB')).unsqueeze(0).to(self.device)

        self.model.eval()
        with torch.no_grad():
            outputs = self.model(image_tensor)
            probabilities = torch.softmax(outputs, dim=1)[0]
            predicted_class = torch.argmax(probabilities).item()

        return {
            'emotion': EMOTIONS[predicted_class],
            'emotion_index': predicted_class,
            'confidence': float(probabilities[predicted_class]),
            'all_probabilities': {
                emotion: float(prob) for emotion, prob in zip(EMOTIONS, probabilities.cpu().numpy())
            }
        }

    def save(self, model_path: str):
        """Save model state dict."""
        os.makedirs(os.path.dirname(model_path), exist_ok=True)
        torch.save({
            'model_state_dict': self.model.state_dict(),
            'num_classes': self.num_classes,
            'classes': self.classes,
            'metrics': self.metrics
        }, model_path)
        print(f"CNN model saved to {model_path}")

    def load(self, model_path: str):
        """Load model state dict."""
        checkpoint = torch.load(model_path, map_location=self.device, weights_only=False)
        self.model.load_state_dict(checkpoint['model_state_dict'])
        self.num_classes = checkpoint.get('num_classes', 4)
        self.classes = checkpoint.get('classes', EMOTIONS)
        self.metrics = checkpoint.get('metrics', {})
        self.is_trained = True
        print(f"CNN model loaded from {model_path}")


def train_cnn_model(cnn_data, output_dir: str = './models', epochs: int = 30):
    """Train and save CNN model."""
    model = CNNSERModel()
    metrics = model.train(cnn_data, epochs=epochs)
    model.save(os.path.join(output_dir, 'cnn_model.pt'))
    return model, metrics


if __name__ == '__main__':
    from features.synthetic_data import generate_training_dataset

    _, _, cnn_data = generate_training_dataset(n_samples_per_class=200)
    model, metrics = train_cnn_model(cnn_data, epochs=20)

    test_img = Image.open(cnn_data[0][0])
    test_pred = model.predict(test_img)
    print(f"\nTest prediction: {test_pred}")
