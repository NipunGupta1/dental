import torch
import cv2
import numpy as np
from pathlib import Path
from ultralytics import YOLO
import logging
import json
from datetime import datetime

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


class DentalInference:
    """Run inference on dental images."""
    
    def __init__(self, model_path=None):
        """Initialize inference engine."""
        if model_path is None:
            # Try to load best model
            model_path = 'models/trained/yolov8_dental/weights/best.pt'
        
        self.model_path = model_path
        self.device = torch.device('cuda' if torch.cuda.is_available() else 'cpu')
        
        self.model = self._load_model()
        if self.model is None:
            logger.warning("Could not load trained model, using pretrained")
            self.model = YOLO('yolov8n.pt')
        
        # Severity mapping
        self.severity_map = {
            'normal': 1,
            'noise': 2,
            'blur': 3,
            'distortion': 4
        }
        
        self.inference_cache = {}
    
    def _load_model(self):
        """Load trained model."""
        try:
            if Path(self.model_path).exists():
                logger.info(f"Loading model from {self.model_path}")
                model = YOLO(self.model_path)
                return model
        except Exception as e:
            logger.warning(f"Error loading model: {e}")
        
        return None
    
    def preprocess_image(self, image_path, size=640):
        """Preprocess image for inference."""
        if isinstance(image_path, str):
            image = cv2.imread(image_path)
        else:
            image = image_path
        
        if image is None:
            raise ValueError("Invalid image")
        
        # Convert BGR to RGB
        image = cv2.cvtColor(image, cv2.COLOR_BGR2RGB)
        
        # Store original
        original_shape = image.shape
        
        # Resize
        image = cv2.resize(image, (size, size))
        
        return image, original_shape
    
    def run_inference(self, image_path, conf=0.5):
        """Run YOLO inference on image."""
        try:
            # Preprocess
            image, original_shape = self.preprocess_image(image_path)
            
            # Inference
            results = self.model(image, conf=conf, verbose=False)
            
            # Parse results
            detections = {
                'boxes': [],
                'confidences': [],
                'classes': [],
                'class_names': []
            }
            
            for result in results:
                if result.boxes is not None:
                    for box in result.boxes:
                        x1, y1, x2, y2 = box.xyxy[0].cpu().numpy()
                        conf = float(box.conf[0])
                        cls_id = int(box.cls[0])
                        cls_name = result.names[cls_id]
                        
                        detections['boxes'].append([x1, y1, x2, y2])
                        detections['confidences'].append(conf)
                        detections['classes'].append(cls_id)
                        detections['class_names'].append(cls_name)
            
            # Calculate overall severity
            severity_score = self._calculate_severity(
                detections['class_names'],
                detections['confidences']
            )
            
            inference_result = {
                'image_path': str(image_path),
                'detections': detections,
                'severity_score': severity_score,
                'timestamp': datetime.now().isoformat(),
                'model_path': str(self.model_path),
                'device': str(self.device)
            }
            
            logger.info(f"Inference complete: {len(detections['boxes'])} detections, severity: {severity_score:.2f}")
            
            return inference_result
        
        except Exception as e:
            logger.error(f"Inference error: {e}")
            return None
    
    def _calculate_severity(self, class_names, confidences, weights=None):
        """Calculate overall severity score (1-10)."""
        if not class_names:
            return 1.0  # No issues
        
        if weights is None:
            weights = {
                'normal': 1,
                'noise': 3,
                'blur': 5,
                'distortion': 9
            }
        
        # Weighted average
        total_score = sum(
            weights.get(name, 1) * conf
            for name, conf in zip(class_names, confidences)
        )
        
        avg_score = total_score / len(class_names) if class_names else 1
        
        # Normalize to 1-10
        severity = min(10, max(1, avg_score))
        
        return severity
    
    def annotate_image(self, image_path, detections, output_path=None):
        """Draw bounding boxes on image."""
        if isinstance(image_path, str):
            image = cv2.imread(image_path)
        else:
            image = image_path.copy()
        
        # Color map for classes
        colors = {
            'normal': (0, 255, 0),      # Green
            'noise': (255, 255, 0),     # Cyan
            'blur': (255, 165, 0),      # Orange
            'distortion': (0, 0, 255)   # Red
        }
        
        # Draw boxes
        for box, conf, cls_name in zip(
            detections['boxes'],
            detections['confidences'],
            detections['class_names']
        ):
            x1, y1, x2, y2 = [int(v) for v in box]
            color = colors.get(cls_name, (255, 255, 255))
            
            # Draw box
            cv2.rectangle(image, (x1, y1), (x2, y2), color, 2)
            
            # Draw label
            label = f"{cls_name} {conf:.2f}"
            cv2.putText(image, label, (x1, y1 - 10),
                       cv2.FONT_HERSHEY_SIMPLEX, 0.5, color, 2)
        
        # Save if output path provided
        if output_path:
            cv2.imwrite(output_path, image)
            logger.info(f"Annotated image saved: {output_path}")
        
        return image
    
    def batch_inference(self, image_paths, conf=0.5):
        """Run inference on multiple images."""
        results = []
        for img_path in image_paths:
            result = self.run_inference(img_path, conf=conf)
            if result:
                results.append(result)
        
        logger.info(f"Batch inference complete: {len(results)} images processed")
        return results
    
    def save_results(self, inference_result, output_dir='results'):
        """Save inference results."""
        output_dir = Path(output_dir)
        output_dir.mkdir(exist_ok=True)
        
        # Save JSON
        json_path = output_dir / f"inference_{datetime.now().strftime('%Y%m%d_%H%M%S')}.json"
        with open(json_path, 'w') as f:
            json.dump(inference_result, f, indent=2, default=str)
        
        logger.info(f"Results saved: {json_path}")
        return json_path


def demo_inference():
    """Demo inference pipeline."""
    logger.info("Starting inference demo...")
    
    # Create inference engine
    inference = DentalInference()
    
    # Try to run on test image (if exists)
    test_images = list(Path('dataset/splits/test').glob('*.png'))
    
    if test_images:
        logger.info(f"Found {len(test_images)} test images")
        
        for img_path in test_images[:5]:
            result = inference.run_inference(img_path)
            
            if result:
                # Annotate
                image = cv2.imread(str(img_path))
                annotated = inference.annotate_image(img_path, result['detections'])
                
                # Save annotated
                output_path = f"results/{img_path.stem}_annotated.jpg"
                Path(output_path).parent.mkdir(exist_ok=True)
                cv2.imwrite(output_path, annotated)
                
                logger.info(f"Processed {img_path.name}: severity {result['severity_score']:.2f}")
    else:
        logger.warning("No test images found")


if __name__ == '__main__':
    demo_inference()
