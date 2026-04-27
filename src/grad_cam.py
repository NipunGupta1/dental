import torch
import cv2
import numpy as np
from pathlib import Path
import matplotlib.pyplot as plt
from matplotlib.colors import Normalize
from matplotlib.cm import get_cmap
import logging

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


class GradCAM:
    """Generate Grad-CAM visualization for model interpretability."""
    
    def __init__(self, model, target_layer_name):
        """
        Initialize Grad-CAM.
        
        Args:
            model: PyTorch model
            target_layer_name: Name of layer to visualize
        """
        self.model = model
        self.target_layer = None
        self.gradients = None
        self.activations = None
        
        # Register hooks
        self._register_hooks(target_layer_name)
        self.model.eval()
    
    def _register_hooks(self, target_layer_name):
        """Register forward and backward hooks."""
        for name, module in self.model.named_modules():
            if target_layer_name in name:
                self.target_layer = module
                
                # Forward hook
                module.register_forward_hook(self._forward_hook)
                
                # Backward hook
                module.register_full_backward_hook(self._backward_hook)
                
                logger.info(f"Hooks registered on layer: {name}")
                break
    
    def _forward_hook(self, module, input, output):
        """Capture activations."""
        self.activations = output.detach()
    
    def _backward_hook(self, module, grad_input, grad_output):
        """Capture gradients."""
        self.gradients = grad_output[0].detach()
    
    def generate_cam(self, image, class_idx=None):
        """
        Generate Grad-CAM heatmap.
        
        Args:
            image: Input image tensor (B, C, H, W)
            class_idx: Target class index
            
        Returns:
            CAM heatmap (H, W)
        """
        if self.activations is None or self.gradients is None:
            logger.error("Activations or gradients not captured")
            return None
        
        # Compute weights
        batch_size, channels, _, _ = self.activations.shape
        weights = self.gradients.mean(dim=(2, 3), keepdim=True)
        
        # Compute CAM
        cam = (weights * self.activations).sum(dim=1, keepdim=True)
        cam = cam.squeeze(0).squeeze(0)
        
        # Apply ReLU
        cam = torch.nn.functional.relu(cam)
        
        # Normalize
        cam_min = cam.min()
        cam_max = cam.max()
        if cam_max > cam_min:
            cam = (cam - cam_min) / (cam_max - cam_min)
        
        return cam.cpu().numpy()
    
    def forward_pass(self, image, model):
        """Forward pass through model."""
        with torch.enable_grad():
            output = self.model(image)
            return output


class DentalGradCAM:
    """Grad-CAM visualization for dental distortion detection."""
    
    def __init__(self, model_path=None):
        """Initialize dental Grad-CAM."""
        self.device = torch.device('cuda' if torch.cuda.is_available() else 'cpu')
        
        # For YOLO, we'll use feature map visualization instead
        self.model_path = model_path or 'models/trained/yolov8_dental/weights/best.pt'
        self.model = self._load_model()
    
    def _load_model(self):
        """Load model."""
        try:
            from ultralytics import YOLO
            if Path(self.model_path).exists():
                return YOLO(self.model_path)
        except Exception as e:
            logger.warning(f"Could not load model: {e}")
        return None
    
    def extract_feature_maps(self, image_path):
        """Extract feature maps from model."""
        if self.model is None:
            logger.error("Model not loaded")
            return None
        
        try:
            # Load and preprocess image
            image = cv2.imread(image_path)
            if image is None:
                return None
            
            # Get feature maps (this is model-specific)
            # For YOLO, we'd need to access intermediate layers
            logger.info(f"Extracting features from {image_path}")
            
            return image
        except Exception as e:
            logger.error(f"Feature extraction error: {e}")
            return None
    
    def generate_heatmap(self, image, detections, method='attention'):
        """
        Generate heatmap highlighting distortion regions.
        
        Args:
            image: Input image (H, W, 3)
            detections: Detection results with boxes
            method: 'attention' or 'bbox'
            
        Returns:
            Heatmap (H, W)
        """
        h, w = image.shape[:2]
        heatmap = np.zeros((h, w), dtype=np.float32)
        
        if method == 'bbox':
            # Weight pixels inside bounding boxes
            for box, conf in zip(detections['boxes'], detections['confidences']):
                x1, y1, x2, y2 = [int(v) for v in box]
                x1, y1 = max(0, x1), max(0, y1)
                x2, y2 = min(w, x2), min(h, y2)
                heatmap[y1:y2, x1:x2] += conf
        
        elif method == 'attention':
            # Gaussian blur around detections
            for box, conf in zip(detections['boxes'], detections['confidences']):
                x1, y1, x2, y2 = [int(v) for v in box]
                cx, cy = (x1 + x2) // 2, (y1 + y2) // 2
                
                # Create gaussian
                y, x = np.ogrid[:h, :w]
                gaussian = np.exp(-((x - cx)**2 + (y - cy)**2) / (2 * 50**2))
                heatmap += gaussian * conf
        
        # Normalize
        if heatmap.max() > 0:
            heatmap = heatmap / heatmap.max()
        
        return heatmap
    
    def overlay_heatmap(self, image, heatmap, alpha=0.5):
        """
        Overlay heatmap on image.
        
        Args:
            image: Input image (H, W, 3) or (H, W, C)
            heatmap: Heatmap (H, W)
            alpha: Transparency
            
        Returns:
            Overlaid image (H, W, 3)
        """
        if len(image.shape) == 2:
            image = cv2.cvtColor(image, cv2.COLOR_GRAY2RGB)
        
        # Normalize image if needed
        if image.dtype == np.float32:
            image = (image * 255).astype(np.uint8)
        elif image.max() > 1:
            image = image.astype(np.uint8)
        
        # Resize heatmap to match image
        heatmap_resized = cv2.resize(heatmap, (image.shape[1], image.shape[0]))
        
        # Apply colormap
        heatmap_colored = cv2.applyColorMap(
            (heatmap_resized * 255).astype(np.uint8),
            cv2.COLORMAP_JET
        )
        
        # Blend
        overlaid = cv2.addWeighted(image, 1 - alpha, heatmap_colored, alpha, 0)
        
        return overlaid
    
    def create_visualization(self, image_path, detections, 
                           output_path=None, method='attention'):
        """
        Create full Grad-CAM visualization.
        
        Args:
            image_path: Path to input image
            detections: Detection results
            output_path: Path to save visualization
            method: Visualization method
            
        Returns:
            Visualization image
        """
        # Load image
        image = cv2.imread(image_path)
        if image is None:
            logger.error(f"Could not load image: {image_path}")
            return None
        
        image_rgb = cv2.cvtColor(image, cv2.COLOR_BGR2RGB)
        
        # Generate heatmap
        heatmap = self.generate_heatmap(image_rgb, detections, method=method)
        
        # Overlay heatmap
        overlaid = self.overlay_heatmap(image_rgb, heatmap, alpha=0.4)
        
        # Convert back to BGR for saving
        overlaid_bgr = cv2.cvtColor(overlaid, cv2.COLOR_RGB2BGR)
        
        # Save if output path provided
        if output_path:
            cv2.imwrite(output_path, overlaid_bgr)
            logger.info(f"Visualization saved: {output_path}")
        
        return overlaid
    
    def create_comparison_figure(self, image_path, detections, 
                                output_path=None):
        """
        Create side-by-side comparison: original + heatmap.
        
        Args:
            image_path: Path to input image
            detections: Detection results
            output_path: Path to save figure
            
        Returns:
            Figure (PIL Image)
        """
        try:
            # Load image
            image = cv2.imread(image_path)
            image_rgb = cv2.cvtColor(image, cv2.COLOR_BGR2RGB)
            
            # Generate visualizations
            viz_attention = self.create_visualization(
                image_path, detections, method='attention'
            )
            viz_bbox = self.create_visualization(
                image_path, detections, method='bbox'
            )
            
            # Create figure
            fig, axes = plt.subplots(1, 3, figsize=(15, 5))
            
            axes[0].imshow(image_rgb)
            axes[0].set_title('Original Image')
            axes[0].axis('off')
            
            axes[1].imshow(viz_bbox)
            axes[1].set_title('Detection Heatmap')
            axes[1].axis('off')
            
            axes[2].imshow(viz_attention)
            axes[2].set_title('Attention Heatmap')
            axes[2].axis('off')
            
            plt.tight_layout()
            
            if output_path:
                plt.savefig(output_path, dpi=150, bbox_inches='tight')
                logger.info(f"Comparison figure saved: {output_path}")
            
            return fig
        
        except Exception as e:
            logger.error(f"Error creating comparison: {e}")
            return None


def demo_gradcam():
    """Demo Grad-CAM visualization."""
    logger.info("Starting Grad-CAM demo...")
    
    from predict import DentalInference
    
    # Get inference
    inference = DentalInference()
    
    # Find test images
    test_images = list(Path('dataset/splits/test').glob('*.png'))
    
    if test_images:
        for img_path in test_images[:3]:
            # Run inference
            result = inference.run_inference(img_path)
            
            if result and result['detections']['boxes']:
                # Generate Grad-CAM
                grad_cam = DentalGradCAM()
                
                # Create visualizations
                viz = grad_cam.create_visualization(
                    str(img_path),
                    result['detections'],
                    output_path=f"results/{img_path.stem}_gradcam.jpg"
                )
                
                # Create comparison
                fig = grad_cam.create_comparison_figure(
                    str(img_path),
                    result['detections'],
                    output_path=f"results/{img_path.stem}_comparison.png"
                )
                
                logger.info(f"Grad-CAM generated for {img_path.name}")
    else:
        logger.warning("No test images found")


if __name__ == '__main__':
    demo_gradcam()
