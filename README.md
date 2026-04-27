# Dental AI Pipeline - Complete Setup

## Project Overview
Full-stack dental imaging analysis system with YOLOv8 model training, web dashboard, and PDF report generation.

## Architecture

```
┌─────────────────┐
│  Raw Dataset    │
│  (DICOM/Images) │
└────────┬────────┘
         │
         ▼
┌─────────────────┐
│  Data Prep      │ ← dataset_prep.py
│ (Cleaning, Aug) │
└────────┬────────┘
         │
         ▼
┌─────────────────┐
│ Model Training  │ ← train.py
│  (YOLOv8 Fine)  │
└────────┬────────┘
         │
         ▼
┌─────────────────┐
│   Trained Model │
│  + Weights      │
└────────┬────────┘
         │
    ┌────┴────┐
    ▼         ▼
┌────────┐ ┌──────────────────┐
│ Pred.  │ │  Web Dashboard   │
│ Script │ │  (Streamlit)     │
└────────┘ │ • Inference      │
           │ • Grad-CAM Viz   │
           │ • PDF Reports    │
           │ • Hardware Link  │
           └──────────────────┘
```

## Folder Structure

```
app22/
├── dataset/
│   ├── raw/                    # Original images
│   ├── processed/              # Preprocessed data
│   └── splits/                 # train/val/test splits
├── models/
│   ├── pretrained/             # YOLOv8 base weights
│   └── trained/                # Fine-tuned weights
├── src/
│   ├── dataset_prep.py         # Data loading & preprocessing
│   ├── train.py                # Model training pipeline
│   ├── predict.py              # Inference script
│   ├── grad_cam.py             # Grad-CAM visualization
│   ├── pdf_report.py           # PDF generation
│   └── hardware_interface.py    # Serial/USB device control
├── dashboard/
│   ├── app.py                  # Streamlit app
│   ├── config.py               # Configuration
│   └── utils.py                # Helper functions
├── notebooks/
│   ├── eda.ipynb               # Data exploration
│   └── results_analysis.ipynb  # Training results
├── tests/
│   └── test_pipeline.py        # Unit tests
├── requirements.txt
├── config.yaml
└── README.md
```

## Setup & Installation

```bash
cd e:\major_project\app22
pip install -r requirements.txt

# Run the full pipeline
python src/train.py
streamlit run dashboard/app.py
```

## Components

### 1. Dataset Preparation (`src/dataset_prep.py`)
- Load dental imaging data (DICOM/PNG)
- Normalize & standardize images
- Data augmentation (rotation, flip, brightness adjustment)
- Create train/val/test splits

### 2. Model Training (`src/train.py`)
- Fine-tune YOLOv8 on dental dataset
- Multi-scale training
- Class-balanced sampling
- Save checkpoints & metrics

### 3. Inference (`src/predict.py`)
- Real-time predictions
- Bounding box detection
- Severity scoring

### 4. Visualization (`src/grad_cam.py`)
- Grad-CAM heatmaps
- Attention maps
- Region highlighting

### 5. Dashboard (`dashboard/app.py`)
- Upload dental images
- View predictions with bboxes
- Grad-CAM overlay
- PDF report generation
- Live hardware integration

### 6. PDF Reports (`src/pdf_report.py`)
- Patient metadata
- Original & annotated images
- Distortion classification
- Severity scores
- Grad-CAM heatmaps

### 7. Hardware Interface (`src/hardware_interface.py`)
- Serial communication for dental devices
- WiFi/USB data transmission
- Real-time image capture

## Quick Start

1. **Prepare Dataset**: Place raw images in `dataset/raw/`
2. **Run Setup**: `python src/dataset_prep.py`
3. **Train Model**: `python src/train.py`
4. **Start Dashboard**: `streamlit run dashboard/app.py`
5. **Generate Reports**: Reports auto-generate in dashboard

## Key Features

✅ YOLOv8 multi-class distortion detection
✅ Real-time predictions with confidence scores
✅ Grad-CAM visualization for explainability
✅ Auto PDF report generation (ReportLab/WeasyPrint)
✅ Web dashboard (Streamlit)
✅ Hardware device integration (serial/USB/WiFi)
✅ Patient data management
✅ Audit trail logging

## Output Examples

- Detection boxes with severity labels
- Heatmaps highlighting problem regions
- PDF reports with patient history
- Hardware sensor data integration
