import torch
from torch import nn
from torch.utils.data import DataLoader, Dataset
import numpy as np
from pathlib import Path
import cv2
import yaml
import logging
from ultralytics import YOLO
import json
from datetime import datetime

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

class DentalDataset(Dataset):
    """Custom dataset for dental images."""
    
    def __init__(self, split_dir, labels_file):
        self.split_dir = Path(split_dir)
        self.labels_file = Path(labels_file)
        
        # Load labels
        import pandas as pd
        self.labels_df = pd.read_csv(self.labels_file)
        self.image_files = self.labels_df['image'].tolist()
        self.image_labels = self.labels_df['label'].tolist()
        
        # Create label mapping
        unique_labels = list(set(self.image_labels))
        self.label_to_idx = {label: idx for idx, label in enumerate(unique_labels)}
        self.idx_to_label = {idx: label for label, idx in self.label_to_idx.items()}
    
    def __len__(self):
        return len(self.image_files)
    
    def __getitem__(self, idx):
        img_path = self.split_dir / self.image_files[idx]
        
        # Load image
        img = cv2.imread(str(img_path))
        img = cv2.cvtColor(img, cv2.COLOR_BGR2RGB)
        img = img.astype(np.float32) / 255.0
        
        # Convert to tensor
        img = torch.from_numpy(np.transpose(img, (2, 0, 1)))
        
        # Get label
        label = self.image_labels[idx]
        label_idx = self.label_to_idx[label]
        label_tensor = torch.tensor(label_idx, dtype=torch.long)
        
        return img, label_tensor, label


class DentalModelTrainer:
    """Train YOLOv8 model on dental dataset."""
    
    def __init__(self, config_path='config.yaml'):
        """Initialize trainer."""
        with open(config_path, 'r') as f:
            self.config = yaml.safe_load(f)
        
        self.device = torch.device('cuda' if torch.cuda.is_available() else 'cpu')
        logger.info(f"Using device: {self.device}")
        
        self.model_dir = Path(self.config['model']['trained_dir'])
        self.model_dir.mkdir(parents=True, exist_ok=True)
        
        self.training_metrics = {
            'epochs': [],
            'loss': [],
            'accuracy': [],
            'val_loss': [],
            'val_accuracy': []
        }
    
    def load_pretrained_model(self, model_name='yolov8n.pt'):
        """Load pretrained YOLOv8 model."""
        logger.info(f"Loading pretrained model: {model_name}")
        try:
            model = YOLO(model_name)
            logger.info("Model loaded successfully")
            return model
        except Exception as e:
            logger.error(f"Error loading model: {e}")
            return None
    
    def prepare_dataset_yaml(self, train_dir, val_dir, num_classes=4):
        """Create dataset YAML for YOLO."""
        dataset_yaml = {
            'path': str(Path(train_dir).parent.parent),
            'train': str(train_dir),
            'val': str(val_dir),
            'nc': num_classes,
            'names': ['normal', 'blur', 'distortion', 'noise']
        }
        
        yaml_path = Path('dataset.yaml')
        with open(yaml_path, 'w') as f:
            yaml.dump(dataset_yaml, f)
        
        logger.info(f"Dataset YAML created: {yaml_path}")
        return yaml_path
    
    def train(self, 
              train_dir='dataset/splits/train',
              val_dir='dataset/splits/val',
              epochs=50,
              batch_size=16,
              img_size=640):
        """Train YOLOv8 model."""
        logger.info("Starting model training...")
        
        # Load model
        model = self.load_pretrained_model()
        if model is None:
            logger.error("Failed to load model")
            return None
        
        # Prepare dataset YAML
        dataset_yaml = self.prepare_dataset_yaml(train_dir, val_dir)
        
        # Train
        try:
            results = model.train(
                data=str(dataset_yaml),
                epochs=epochs,
                imgsz=img_size,
                batch=batch_size,
                device=0 if torch.cuda.is_available() else 'cpu',
                patience=10,
                save=True,
                project='models/trained',
                name='yolov8_dental',
                pretrained=True,
                optimizer='SGD',
                lr0=0.01,
                momentum=0.937,
                weight_decay=0.0005,
                warmup_epochs=3,
                verbose=True,
            )
            
            logger.info("Training completed successfully")
            
            # Save training metrics
            self._save_training_metrics(results)
            
            return model
        
        except Exception as e:
            logger.error(f"Training error: {e}")
            return None
    
    def _save_training_metrics(self, results):
        """Save training metrics to file."""
        metrics = {
            'timestamp': datetime.now().isoformat(),
            'results': str(results),
            'model_path': 'models/trained/yolov8_dental/weights/best.pt'
        }
        
        metrics_path = self.model_dir / 'training_metrics.json'
        with open(metrics_path, 'w') as f:
            json.dump(metrics, f, indent=2)
        
        logger.info(f"Training metrics saved: {metrics_path}")
    
    def validate(self, model, val_dir='dataset/splits/val'):
        """Validate trained model."""
        logger.info("Validating model...")
        
        try:
            metrics = model.val()
            logger.info(f"Validation metrics: {metrics}")
            return metrics
        except Exception as e:
            logger.error(f"Validation error: {e}")
            return None
    
    def export_model(self, model, format='onnx'):
        """Export model to different formats."""
        logger.info(f"Exporting model to {format}...")
        
        try:
            export_path = model.export(format=format)
            logger.info(f"Model exported to: {export_path}")
            return export_path
        except Exception as e:
            logger.error(f"Export error: {e}")
            return None
    
    def run_full_training(self,
                         train_dir='dataset/splits/train',
                         val_dir='dataset/splits/val',
                         epochs=50,
                         batch_size=16):
        """Run complete training pipeline."""
        logger.info("="*60)
        logger.info("STARTING FULL TRAINING PIPELINE")
        logger.info("="*60)
        
        # Check if data exists
        if not Path(train_dir).exists() or not Path(val_dir).exists():
            logger.error("Training data not found. Run dataset_prep.py first!")
            return None
        
        # Train model
        model = self.train(
            train_dir=train_dir,
            val_dir=val_dir,
            epochs=epochs,
            batch_size=batch_size
        )
        
        if model is None:
            logger.error("Training failed")
            return None
        
        # Validate
        val_metrics = self.validate(model, val_dir)
        
        # Export for production
        # onnx_path = self.export_model(model, format='onnx')
        # pt_path = self.export_model(model, format='pt')
        
        logger.info("="*60)
        logger.info("TRAINING PIPELINE COMPLETE")
        logger.info("="*60)
        logger.info(f"Model saved to: models/trained/yolov8_dental/weights/best.pt")
        
        return model


def run_quick_demo():
    """Run a quick training demo with sample data."""
    from dataset_prep import DatasetPreparator, create_sample_dataset
    
    logger.info("Running quick demo...")
    
    # Create sample data
    create_sample_dataset()
    
    # Prepare dataset
    preparator = DatasetPreparator()
    preparator.run_full_pipeline(augment=True)
    
    # Train model
    trainer = DentalModelTrainer()
    model = trainer.run_full_training(
        epochs=3,  # Quick demo
        batch_size=8
    )
    
    return model


if __name__ == '__main__':
    # Option 1: Quick demo (if no data)
    try:
        trainer = DentalModelTrainer()
        model = trainer.run_full_training()
    except FileNotFoundError:
        logger.info("Dataset not found. Running with sample data...")
        run_quick_demo()
