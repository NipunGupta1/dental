# Dental AI Pipeline - Technical Architecture

## System Overview

```
┌─────────────────────────────────────────────────────────────────┐
│                    DENTAL AI PIPELINE                           │
├─────────────────────────────────────────────────────────────────┤
│                                                                   │
│  INPUT SOURCES                                                   │
│  ├─ Upload Images                                               │
│  ├─ Camera Capture                                              │
│  └─ Hardware Devices (Serial/USB/WiFi)                         │
│           │                                                      │
│           ▼                                                      │
│  ┌──────────────────────────────────────────────────────────┐  │
│  │        DATA PREPARATION & PREPROCESSING                 │  │
│  ├──────────────────────────────────────────────────────────┤  │
│  │ • Image Loading (JPEG, PNG)                             │  │
│  │ • Normalization & Resizing (640×640)                    │  │
│  │ • Data Augmentation (Rotation, Flip, Brightness)       │  │
│  │ • Train/Val/Test Split (70%/15%/15%)                   │  │
│  └──────────────────────────────────────────────────────────┘  │
│           │                                                      │
│           ▼                                                      │
│  ┌──────────────────────────────────────────────────────────┐  │
│  │           MODEL TRAINING PIPELINE                        │  │
│  ├──────────────────────────────────────────────────────────┤  │
│  │ • YOLOv8 Backbone (nano/small/medium)                  │  │
│  │ • Multi-class Detection (4 classes)                      │  │
│  │ • Loss Functions: Classification + Localization          │  │
│  │ • Validation & Checkpointing                            │  │
│  │ • Model Export (PT, ONNX)                               │  │
│  └──────────────────────────────────────────────────────────┘  │
│           │                                                      │
│           ▼                                                      │
│  ┌──────────────────────────────────────────────────────────┐  │
│  │              INFERENCE ENGINE                            │  │
│  ├──────────────────────────────────────────────────────────┤  │
│  │ • Real-time Detection                                    │  │
│  │ • Confidence Scoring                                     │  │
│  │ • Bounding Box Generation                                │  │
│  │ • Severity Scoring (1-10)                               │  │
│  │ • Result Caching                                         │  │
│  └──────────────────────────────────────────────────────────┘  │
│           │                                                      │
│     ┌─────┴──────┬──────────┬──────────┐                        │
│     ▼            ▼          ▼          ▼                        │
│  ┌────────┐  ┌────────┐  ┌────────┐  ┌────────┐               │
│  │ Grad-  │  │ Report │  │ Annot- │  │ JSON   │               │
│  │ CAM    │  │ Gen    │  │ ation  │  │ Export │               │
│  └────────┘  └────────┘  └────────┘  └────────┘               │
│                                                                   │
│  OUTPUTS                                                         │
│  ├─ Annotated Images                                            │
│  ├─ Heatmaps (Grad-CAM)                                         │
│  ├─ PDF Reports                                                 │
│  ├─ JSON Results                                                │
│  └─ Dashboard Display                                           │
│           │                                                      │
│           ▼                                                      │
│  ┌──────────────────────────────────────────────────────────┐  │
│  │    STREAMLIT DASHBOARD (Web Interface)                   │  │
│  ├──────────────────────────────────────────────────────────┤  │
│  │ • Real-time Analysis                                     │  │
│  │ • Image Upload & Camera                                  │  │
│  │ • Visualization (Boxes, Heatmaps)                        │  │
│  │ • Report Generation                                      │  │
│  │ • Hardware Integration                                   │  │
│  │ • Patient Management                                     │  │
│  └──────────────────────────────────────────────────────────┘  │
│                                                                   │
└─────────────────────────────────────────────────────────────────┘
```

---

## Data Flow

### Training Phase
```
Raw Images (DICOM/PNG/JPG)
         │
         ▼
   Normalization (640×640)
         │
         ▼
   Augmentation (3x)
         │
         ▼
Train/Val/Test Splits
    /    |    \
   /     |     \
70%    15%     15%
  │      │      │
  ▼      ▼      ▼
Train   Val    Test
  │      │      │
  │      └─────┬─────┐
  │            │     │
  ▼            ▼     ▼
[Model Training] Val Check
         │            │
         ▼            ▼
    Best Weights  Metrics
         │
         ▼
   Saved Model
```

### Inference Phase
```
Input Image
    │
    ▼
Preprocessing (640×640)
    │
    ▼
[Inference Model]
    │
    ├─ Bounding Boxes
    ├─ Class Predictions
    └─ Confidence Scores
         │
    ┌────┴────┐
    ▼         ▼
Annotations  Grad-CAM
    │         │
    └────┬────┘
         ▼
   Severity Score
         │
    ┌────┴────┬────────┐
    ▼         ▼        ▼
Dashboard Report  Archive
```

---

## Component Architecture

### 1. Data Pipeline (`src/dataset_prep.py`)
```python
class DatasetPreparator:
    - load_images()           # Load from directory
    - normalize_images()      # Resize & normalize
    - augment_images()        # Apply transforms
    - create_train_val_test_split()
    - save_splits()           # Save to disk
    - generate_yolo_annotations()
    - run_full_pipeline()     # Complete flow
```

**Key Methods:**
- Image loading with error handling
- Albumentations for data augmentation
- Stratified splits by class
- YOLO format annotation generation

---

### 2. Training Pipeline (`src/train.py`)
```python
class DentalModelTrainer:
    - load_pretrained_model()      # YOLOv8
    - prepare_dataset_yaml()       # YOLO config
    - train()                      # Training loop
    - validate()                   # Validation
    - export_model()               # Export formats
    - run_full_training()          # Complete flow
```

**Configuration:**
- Model: YOLOv8 (nano/small/medium)
- Optimizer: SGD with momentum
- Learning rate: 0.01 (with warmup)
- Batch size: 16 (configurable)
- Epochs: 50 (with early stopping)

---

### 3. Inference Engine (`src/predict.py`)
```python
class DentalInference:
    - load_model()             # Load trained model
    - preprocess_image()       # Image prep
    - run_inference()          # Run detection
    - annotate_image()         # Draw boxes
    - batch_inference()        # Multiple images
    - save_results()           # Export results
    - _calculate_severity()    # Severity scoring
```

**Outputs:**
- Bounding boxes [x1, y1, x2, y2]
- Confidence scores [0-1]
- Class labels
- Severity score [1-10]

---

### 4. Visualization (`src/grad_cam.py`)
```python
class DentalGradCAM:
    - extract_feature_maps()    # Get intermediate features
    - generate_heatmap()        # Attention maps
    - overlay_heatmap()         # Blend on image
    - create_visualization()    # Full visualization
    - create_comparison_figure() # Side-by-side
```

**Methods:**
- Attention-based heatmaps
- Bounding box highlighting
- Colormap application
- PIL/Matplotlib rendering

---

### 5. Report Generation (`src/pdf_report.py`)
```python
class DentalReportGenerator:
    - _create_header_table()      # Patient info
    - _create_analysis_summary()  # Results table
    - _create_findings_section()  # Findings text
    - _create_recommendations()   # Recommendations
    - generate_pdf_report()       # Full PDF
    - generate_summary_report()   # Text report
```

**PDF Includes:**
- Patient information
- Analysis summary table
- Detailed findings
- Recommendations
- Annotated images
- Heatmaps (optional)

---

### 6. Hardware Interface (`src/hardware_interface.py`)
```python
class SerialDeviceInterface:
    - connect()         # Establish connection
    - write_command()   # Send commands
    - read_response()   # Get responses
    - get_device_info() # Device metadata
    - trigger_image()   # Capture

class NetworkDeviceInterface:
    - connect()         # TCP connection
    - send_request()    # JSON requests
    - receive_response()

class DentalDeviceManager:
    - connect()         # Universal connect
    - disconnect()
    - capture_image()   # Image acquisition
    - stream_images()   # Continuous capture
    - save_capture_log()
```

**Supported Devices:**
- Serial: USB/COM devices
- Network: WiFi/Ethernet
- Both: Async image streaming

---

### 7. Dashboard (`dashboard/app.py`)
```
Pages:
├─ Dashboard (📊)
│  └─ Metrics & recent analyses
├─ Analysis (🔍)
│  └─ Image upload, inference, visualization
├─ Reports (📄)
│  └─ PDF generation
├─ Hardware (🔌)
│  └─ Device connection & control
└─ Settings (⚙️)
   └─ Model & system configuration
```

**Features:**
- Real-time file upload
- Camera integration
- Streamlit cache for models
- Session state management
- Multi-tab interface
- Download functionality

---

## Model Specifications

### YOLOv8 Detection Model

**Architecture:**
```
Input (640×640×3)
  │
  ▼
Backbone (CSPDarknet)
  │
  ├─ Convolutional layers
  ├─ Residual blocks
  └─ Feature pyramid
       │
       ▼
Neck (PAFPN)
  │
  ├─ Multi-scale features
  └─ Feature fusion
       │
       ▼
Head (Decoupled)
  │
  ├─ Classification head
  └─ Localization head
       │
       ▼
Output:
├─ 4 bounding boxes per anchor
├─ Class probabilities (4 classes)
└─ Objectness scores
```

**Classes:**
1. Normal (no distortion)
2. Blur (motion/focus blur)
3. Distortion (barrel/pincushion)
4. Noise (artifacts/compression)

**Performance:**
- Inference: 5-10ms per image (GPU)
- Model Size: ~100MB
- Parameters: ~3.2M
- Anchor boxes: 3 scales × 3 aspect ratios

---

## Configuration File Structure

```yaml
# config.yaml

dataset:
  raw_dir: dataset/raw
  processed_dir: dataset/processed
  splits_dir: dataset/splits
  train_ratio: 0.7
  val_ratio: 0.15
  image_size: 640

training:
  epochs: 50
  batch_size: 16
  learning_rate: 0.01
  optimizer: SGD
  device: cuda  # or cpu

inference:
  confidence_threshold: 0.5
  iou_threshold: 0.45

gradcam:
  enabled: true
  alpha: 0.5
  colormap: jet

reports:
  format: pdf
  include_images: true
  include_heatmap: true
```

---

## Error Handling & Logging

```python
# Logging Setup
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    handlers=[
        logging.FileHandler('dental_ai.log'),
        logging.StreamHandler()
    ]
)
```

**Log Levels:**
- DEBUG: Detailed info
- INFO: General progress
- WARNING: Potential issues
- ERROR: Failures
- CRITICAL: System failure

---

## Performance Metrics

### Training Metrics
- Loss (detection + classification)
- Precision, Recall, mAP
- Validation accuracy
- Training time per epoch

### Inference Metrics
- Latency (ms)
- Throughput (images/sec)
- Memory usage
- GPU utilization

### System Metrics
- CPU usage
- Memory consumption
- Disk I/O
- Network bandwidth

---

## Deployment Considerations

### Production Deployment
1. **Model Serving:**
   - Docker containerization
   - FastAPI/Flask server
   - Model versioning

2. **Scalability:**
   - GPU batch processing
   - Load balancing
   - Caching layer

3. **Security:**
   - Input validation
   - Authentication
   - Data encryption
   - Audit logging

4. **Monitoring:**
   - Model performance tracking
   - Error rates
   - Latency monitoring
   - Resource usage

---

## Integration Interfaces

### REST API (Future)
```
POST /api/analyze
├─ Input: Image file
└─ Output: JSON results

POST /api/report
├─ Input: Analysis ID
└─ Output: PDF report

GET /api/status
└─ Output: System status

POST /api/device/connect
├─ Input: Device config
└─ Output: Connection status
```

### Database Schema (Future)
```sql
patients:
  - patient_id (PK)
  - name
  - email
  - created_at

analyses:
  - analysis_id (PK)
  - patient_id (FK)
  - image_path
  - severity_score
  - detections (JSON)
  - created_at

reports:
  - report_id (PK)
  - analysis_id (FK)
  - pdf_path
  - generated_at
```

---

## Future Enhancements

1. **Multi-model Support:**
   - YOLOv8 variants (small, medium, large)
   - Alternative architectures (Faster R-CNN, RetinaNet)
   - Ensemble methods

2. **Advanced Visualization:**
   - 3D heatmaps
   - Interactive dashboards
   - Real-time streaming

3. **Integration:**
   - DICOM support
   - HL7/FHIR standards
   - EHR system integration
   - Cloud storage (AWS S3, Azure Blob)

4. **Performance:**
   - Model quantization
   - Edge deployment
   - Mobile app

5. **AI Improvements:**
   - Transfer learning
   - Few-shot learning
   - Explainability (SHAP, LIME)

---

## References

- **YOLOv8:** https://github.com/ultralytics/ultralytics
- **Streamlit:** https://streamlit.io
- **PyTorch:** https://pytorch.org
- **OpenCV:** https://opencv.org
- **ReportLab:** https://www.reportlab.com
