import os
import cv2
import numpy as np
import pandas as pd
from pathlib import Path
import yaml
from sklearn.model_selection import train_test_split
from PIL import Image
import albumentations as A
import logging

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

class DatasetPreparator:
    """Prepare dental imaging dataset for model training."""
    
    def __init__(self, config_path='config.yaml'):
        """Initialize dataset preparator."""
        with open(config_path, 'r') as f:
            self.config = yaml.safe_load(f)
        
        self.raw_dir = Path(self.config['dataset']['raw_dir'])
        self.processed_dir = Path(self.config['dataset']['processed_dir'])
        self.splits_dir = Path(self.config['dataset']['splits_dir'])
        
        # Create directories
        for d in [self.processed_dir, self.splits_dir]:
            d.mkdir(parents=True, exist_ok=True)
        
        self.transforms = self._get_augmentation_transforms()
    
    def _get_augmentation_transforms(self):
        """Define data augmentation pipeline."""
        return A.Compose([
            A.HorizontalFlip(p=0.5),
            A.VerticalFlip(p=0.3),
            A.Rotate(limit=30, p=0.5),
            A.GaussNoise(p=0.2),
            A.GaussianBlur(blur_limit=3, p=0.2),
            A.RandomBrightnessContrast(p=0.3),
            A.Equalize(p=0.2),
        ])
    
    def load_images(self, data_dir=None):
        """Load all images from directory."""
        if data_dir is None:
            data_dir = self.raw_dir
        
        images = []
        labels = []
        
        if not data_dir.exists():
            logger.warning(f"Directory {data_dir} does not exist. Creating sample structure.")
            data_dir.mkdir(parents=True, exist_ok=True)
            return [], []
        
        for img_file in sorted(data_dir.glob('**/*.jpg')) + sorted(data_dir.glob('**/*.png')):
            try:
                img = cv2.imread(str(img_file))
                if img is None:
                    continue
                
                images.append(img)
                # Extract label from filename (format: image_distortion_type.jpg)
                label = img_file.stem.split('_')[-1] if '_' in img_file.stem else 'normal'
                labels.append(label)
                logger.info(f"Loaded {img_file.name}")
            except Exception as e:
                logger.error(f"Error loading {img_file}: {e}")
        
        return images, labels
    
    def normalize_images(self, images):
        """Normalize image pixel values."""
        normalized = []
        for img in images:
            # Convert to RGB if grayscale
            if len(img.shape) == 2:
                img = cv2.cvtColor(img, cv2.COLOR_GRAY2RGB)
            
            # Resize to standard size
            img = cv2.resize(img, (640, 640))
            
            # Normalize to [0, 1]
            img = img.astype(np.float32) / 255.0
            normalized.append(img)
        
        return normalized
    
    def augment_images(self, images, labels, augment_factor=3):
        """Apply data augmentation."""
        augmented_images = []
        augmented_labels = []
        
        for img, label in zip(images, labels):
            # Add original
            augmented_images.append(img)
            augmented_labels.append(label)
            
            # Add augmented versions
            img_uint8 = (img * 255).astype(np.uint8)
            for _ in range(augment_factor):
                try:
                    augmented = self.transforms(image=img_uint8)['image']
                    augmented = augmented.astype(np.float32) / 255.0
                    augmented_images.append(augmented)
                    augmented_labels.append(label)
                except Exception as e:
                    logger.error(f"Augmentation error: {e}")
        
        logger.info(f"Dataset augmented: {len(images)} → {len(augmented_images)} images")
        return augmented_images, augmented_labels
    
    def create_train_val_test_split(self, images, labels, 
                                     train_ratio=0.7, val_ratio=0.15):
        """Split dataset into train/val/test sets."""
        test_ratio = 1 - train_ratio - val_ratio
        
        # First split: train vs temp (val+test)
        X_train, X_temp, y_train, y_temp = train_test_split(
            images, labels, test_size=1-train_ratio, 
            random_state=42, stratify=labels
        )
        
        # Second split: val vs test
        val_test_ratio = val_ratio / (val_ratio + test_ratio)
        X_val, X_test, y_val, y_test = train_test_split(
            X_temp, y_temp, test_size=1-val_test_ratio,
            random_state=42, stratify=y_temp
        )
        
        splits = {
            'train': (X_train, y_train),
            'val': (X_val, y_val),
            'test': (X_test, y_test)
        }
        
        for split_name, (imgs, lbls) in splits.items():
            logger.info(f"{split_name}: {len(imgs)} images")
        
        return splits
    
    def save_splits(self, splits):
        """Save train/val/test splits to disk."""
        for split_name, (images, labels) in splits.items():
            split_dir = self.splits_dir / split_name
            split_dir.mkdir(exist_ok=True)
            
            for idx, (img, label) in enumerate(zip(images, labels)):
                # Save image
                img_uint8 = (img * 255).astype(np.uint8)
                img_path = split_dir / f"image_{idx:06d}.png"
                cv2.imwrite(str(img_path), img_uint8)
            
            # Save labels CSV
            labels_df = pd.DataFrame({
                'image': [f"image_{i:06d}.png" for i in range(len(labels))],
                'label': labels
            })
            labels_df.to_csv(split_dir / 'labels.csv', index=False)
            logger.info(f"Saved {split_name} split: {len(images)} images")
    
    def generate_yolo_annotations(self, images, labels):
        """Generate YOLO format annotations (placeholder for actual bbox data)."""
        # This would be populated with actual bounding box annotations
        # Format: class_id center_x center_y width height (normalized)
        annotations = []
        for img, label in zip(images, labels):
            h, w = img.shape[:2]
            # Placeholder: center object in image
            annotation = f"0 0.5 0.5 0.8 0.8"  # Dummy values
            annotations.append(annotation)
        return annotations
    
    def run_full_pipeline(self, augment=True):
        """Run complete data preparation pipeline."""
        logger.info("Starting dataset preparation pipeline...")
        
        # Step 1: Load images
        logger.info("Step 1: Loading raw images...")
        images, labels = self.load_images()
        
        if len(images) == 0:
            logger.warning("No images found. Creating sample dataset structure.")
            return
        
        logger.info(f"Loaded {len(images)} images with {len(set(labels))} classes")
        
        # Step 2: Normalize
        logger.info("Step 2: Normalizing images...")
        images = self.normalize_images(images)
        
        # Step 3: Augment (optional)
        if augment and len(images) < 100:
            logger.info("Step 3: Augmenting dataset...")
            images, labels = self.augment_images(images, labels, augment_factor=3)
        
        # Step 4: Create splits
        logger.info("Step 4: Creating train/val/test splits...")
        splits = self.create_train_val_test_split(images, labels)
        
        # Step 5: Save splits
        logger.info("Step 5: Saving splits...")
        self.save_splits(splits)
        
        logger.info("Dataset preparation complete!")
        return splits


def create_sample_dataset():
    """Create a sample dataset for testing."""
    raw_dir = Path('dataset/raw')
    raw_dir.mkdir(parents=True, exist_ok=True)
    
    distortion_types = ['normal', 'blur', 'distortion', 'noise']
    
    for dtype in distortion_types:
        for i in range(10):
            # Create random synthetic image
            img = np.random.randint(50, 200, (640, 640, 3), dtype=np.uint8)
            
            # Add different effects
            if dtype == 'blur':
                img = cv2.GaussianBlur(img, (15, 15), 0)
            elif dtype == 'distortion':
                # Simulate barrel distortion
                h, w = img.shape[:2]
                x, y = np.meshgrid(np.linspace(-1, 1, w), np.linspace(-1, 1, h))
                r = np.sqrt(x**2 + y**2)
                img = cv2.remap(img, (x*r).astype(np.float32), (y*r).astype(np.float32), 
                                cv2.INTER_LINEAR)
            elif dtype == 'noise':
                noise = np.random.normal(0, 25, img.shape)
                img = np.clip(img + noise, 0, 255).astype(np.uint8)
            
            filename = raw_dir / f"sample_{dtype}_{i:02d}.jpg"
            cv2.imwrite(str(filename), img)
    
    logger.info(f"Created sample dataset in {raw_dir}")


if __name__ == '__main__':
    # Create sample dataset first
    create_sample_dataset()
    
    # Run pipeline
    preparator = DatasetPreparator()
    splits = preparator.run_full_pipeline(augment=True)
