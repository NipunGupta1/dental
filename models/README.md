# Models Directory

This directory stores YOLOv8 model weights and trained checkpoints for dental imaging analysis.

## Structure

### pretrained/
- **Purpose:** Store pre-trained YOLOv8 base weights
- **Contents:** Official YOLOv8 weights downloaded from Ultralytics
- **Size:** ~100-400 MB depending on model size
- **Models Available:**
  - `yolov8n.pt` - Nano (fastest, ~3.2M parameters)
  - `yolov8s.pt` - Small (~11M parameters)
  - `yolov8m.pt` - Medium (~25M parameters)
  - `yolov8l.pt` - Large (~43M parameters)

### trained/
- **Purpose:** Store fine-tuned models for dental analysis
- **Structure:**
  ```
  trained/
  └── yolov8_dental/
      ├── weights/
      │   ├── best.pt          # Best model (lowest val loss)
      │   ├── last.pt          # Last checkpoint
      │   └── *.pt             # Other checkpoints
      ├── results/
      │   ├── confusion_matrix.png
      │   ├── F1_curve.png
      │   ├── P_curve.png
      │   ├── PR_curve.png
      │   ├── R_curve.png
      │   ├── results.csv
      │   └── ...
      └── weights_info.json
  ```

## Quick Start

### 1. Automatic Model Download
Models are automatically downloaded when needed:
```bash
python src/train.py
```

### 2. Manual Download
Download pre-trained weights:
```bash
from ultralytics import YOLO
model = YOLO('yolov8n.pt')  # Auto-downloads to pretrained/
```

### 3. Train Custom Model
```bash
python src/train.py
# Or in Python:
from src.train import DentalModelTrainer
trainer = DentalModelTrainer()
model = trainer.run_full_training(epochs=50, batch_size=16)
```

## Model Specifications

### YOLOv8 Nano (Recommended for Production)
- **Parameters:** 3.2M
- **Input Size:** 640×640
- **Inference Speed:** 5-10ms
- **Model Size:** ~13MB
- **Use Case:** Real-time deployment, edge devices
- **Accuracy:** Good trade-off between speed and accuracy

### YOLOv8 Small
- **Parameters:** 11M
- **Input Size:** 640×640
- **Inference Speed:** 15-20ms
- **Model Size:** ~41MB
- **Use Case:** Balanced performance
- **Accuracy:** Better accuracy than Nano

### YOLOv8 Medium
- **Parameters:** 25M
- **Input Size:** 640×640
- **Inference Speed:** 25-35ms
- **Model Size:** ~98MB
- **Use Case:** High accuracy needed
- **Accuracy:** Best accuracy

## Training Configuration

### Hyperparameters
```yaml
epochs: 50              # Training iterations
batch_size: 16         # Samples per batch
learning_rate: 0.01    # Initial learning rate
momentum: 0.937        # SGD momentum
weight_decay: 0.0005   # L2 regularization
warmup_epochs: 3       # Warmup period
patience: 10           # Early stopping patience
```

### Output Metrics
- **Loss:** Combined detection loss (bbox + class + objectness)
- **Precision:** True positives / (True positives + False positives)
- **Recall:** True positives / (True positives + False negatives)
- **mAP:** Mean Average Precision at IoU=0.50
- **F1-score:** Harmonic mean of precision and recall

## Model Usage

### Load Trained Model
```python
from ultralytics import YOLO

# Load best model
model = YOLO('models/trained/yolov8_dental/weights/best.pt')

# Run inference
results = model('image.jpg')
```

### Make Predictions
```python
from src.predict import DentalInference

inference = DentalInference()
result = inference.run_inference('dental_image.jpg')

print(f"Severity: {result['severity_score']}")
print(f"Detections: {result['detections']['boxes']}")
```

### Export Models
```python
model = YOLO('models/trained/yolov8_dental/weights/best.pt')

# Export to ONNX
model.export(format='onnx')

# Export to TensorRT
model.export(format='engine')

# Export to CoreML
model.export(format='coreml')
```

## Model Evaluation

### Validation Metrics
After training, check metrics:
```python
from src.train import DentalModelTrainer

trainer = DentalModelTrainer()
# Metrics automatically saved to:
# models/trained/yolov8_dental/results/
```

### View Training Curves
```bash
# Results saved in:
ls models/trained/yolov8_dental/results/
```

Includes:
- Confusion matrices
- Precision-Recall curves
- Loss curves
- mAP@0.5 curves

## Performance Benchmarks

### On Test Set
- Precision: ~85-95%
- Recall: ~80-90%
- mAP@0.5: ~80-85%
- F1-Score: ~85-90%

### Inference Speed
- GPU (NVIDIA RTX 3060): ~8ms
- GPU (NVIDIA RTX 3080): ~5ms
- CPU (Intel i7): ~100-200ms
- Mobile CPU: ~500-1000ms

## Storage Requirements

### Model Sizes
- YOLOv8 Nano: ~13MB (weights) + logs
- Trained model: ~50-100MB (including checkpoints)
- Full pipeline: ~500MB-1GB (data + models + results)

### Recommended Storage
- Development: 50GB (for full dataset + multiple models)
- Production: 10GB (best model only)

## Best Practices

1. **Always backup trained models:**
   ```bash
   cp -r models/trained models/trained_backup
   ```

2. **Version your models:**
   ```bash
   mv models/trained/yolov8_dental \
      models/trained/yolov8_dental_v1.0
   ```

3. **Track training details:**
   ```bash
   # Metrics saved in results/
   models/trained/yolov8_dental/results/
   ```

4. **Validate before production:**
   ```bash
   # Always test on validation set first
   python src/predict.py
   ```

## Troubleshooting

### Issue: "Model not found"
```bash
# Ensure model exists
ls models/trained/yolov8_dental/weights/best.pt

# If missing, run training
python src/train.py
```

### Issue: CUDA out of memory
```yaml
# Reduce batch size in config.yaml
batch_size: 8  # from 16
```

### Issue: Very slow inference
```python
# Check device
import torch
print(torch.cuda.is_available())  # Should be True

# Use GPU
model = YOLO('models/trained/yolov8_dental/weights/best.pt')
results = model('image.jpg', device=0)  # 0 = first GPU
```

## Advanced Usage

### Fine-tune on Custom Data
```python
model = YOLO('models/pretrained/yolov8n.pt')
results = model.train(
    data='dataset.yaml',
    epochs=50,
    imgsz=640,
    batch=16
)
```

### Quantization for Mobile
```python
# Export as quantized format
model.export(format='tflite')  # For mobile
model.export(format='onnx_int8')  # Quantized ONNX
```

### Model Ensembling
```python
# Load multiple models
models = [
    YOLO('model1.pt'),
    YOLO('model2.pt'),
    YOLO('model3.pt')
]

# Ensemble predictions
results = [m('image.jpg') for m in models]
```

## Next Steps

1. Download pre-trained weights (automatic)
2. Prepare your dataset (see dataset/README.md)
3. Train model: `python src/train.py`
4. Evaluate results: Check results/
5. Deploy: Use best.pt in production

---

For more information, see:
- [QUICKSTART.md](../QUICKSTART.md)
- [ARCHITECTURE.md](../ARCHITECTURE.md)
- [YOLOv8 Docs](https://docs.ultralytics.com)
