# Dental AI Pipeline - Quick Start Guide

## 🚀 Quick Start (5 minutes)

### 1. Installation

```bash
cd e:\major_project\app22

# Create virtual environment
python -m venv venv
venv\Scripts\activate

# Install dependencies
pip install -r requirements.txt
```

### 2. Run Full Pipeline

```bash
# Run complete pipeline: data prep → training → inference → reports
python main.py

# Or with specific steps
python main.py --skip-train        # Skip training, use existing model
python main.py --skip-inference    # Skip inference demo
python main.py --skip-reports      # Skip report generation
```

### 3. Start Dashboard

```bash
streamlit run dashboard/app.py
```

The dashboard will open in your browser at `http://localhost:8501`

---

## 📊 Dashboard Features

### 1. **Analysis Tab** 📊
- Upload dental images (JPG, PNG)
- Real-time AI detection with confidence scores
- Severity assessment (1-10 scale)
- Grad-CAM visualization showing problem areas

### 2. **Reports Tab** 📄
- Generate professional PDF reports
- Include patient information
- Automated findings and recommendations
- Multi-image comprehensive reports

### 3. **Hardware Tab** 🔌
- Connect USB/Serial dental devices
- WiFi device integration
- Real-time image streaming
- Device status monitoring

---

## 🔧 Individual Components

### Dataset Preparation
```bash
python src/dataset_prep.py
```
- Loads images from `dataset/raw/`
- Normalizes and augments data
- Creates train/val/test splits

### Model Training
```bash
python src/train.py
```
- Fine-tunes YOLOv8 on dental dataset
- Saves best model to `models/trained/`

### Inference
```bash
python src/predict.py
```
- Tests model on sample images
- Generates annotated images
- Saves results

### Grad-CAM Visualization
```bash
python src/grad_cam.py
```
- Creates heatmaps highlighting problem regions
- Comparison visualizations
- Attention maps

### Report Generation
```bash
python src/pdf_report.py
```
- Generates professional PDF reports
- Summary text reports
- Patient information included

---

## 📁 Project Structure

```
app22/
├── dataset/          # Data directory
│   ├── raw/         # Original images
│   ├── processed/   # Preprocessed data
│   └── splits/      # Train/val/test
├── models/          # Model storage
│   ├── pretrained/  # Base models
│   └── trained/     # Fine-tuned weights
├── src/             # Core modules
│   ├── dataset_prep.py
│   ├── train.py
│   ├── predict.py
│   ├── grad_cam.py
│   ├── pdf_report.py
│   └── hardware_interface.py
├── dashboard/       # Streamlit app
│   ├── app.py
│   ├── config.py
│   └── utils.py
├── results/         # Output directory
├── reports/         # Generated PDFs
├── main.py          # Main pipeline
├── config.yaml      # Configuration
└── requirements.txt
```

---

## 🎯 Configuration

Edit `config.yaml` to customize:

```yaml
dataset:
  train_ratio: 0.7    # Training data percentage
  image_size: 640     # Model input size

training:
  epochs: 50          # Training epochs
  batch_size: 16      # Batch size
  learning_rate: 0.01

inference:
  confidence_threshold: 0.5  # Detection confidence

hardware:
  serial:
    port: "COM3"      # Serial port for devices
    baudrate: 115200
```

---

## 🧪 Testing

```bash
pytest tests/test_pipeline.py -v
```

---

## 💡 Usage Examples

### Example 1: Analyze Single Image
```python
from src.predict import DentalInference

inference = DentalInference()
result = inference.run_inference("dental_image.jpg")

print(f"Severity: {result['severity_score']:.1f}/10")
print(f"Detections: {len(result['detections']['boxes'])}")
```

### Example 2: Generate Report
```python
from src.pdf_report import DentalReportGenerator

generator = DentalReportGenerator(patient_name="John Doe")
pdf_path = generator.generate_pdf_report(result)
```

### Example 3: Connect Device
```python
from src.hardware_interface import DentalDeviceManager

manager = DentalDeviceManager(device_type='serial', port='COM3')
if manager.connect():
    image_path = manager.capture_image(save_path="captured/image.jpg")
```

---

## 📊 Model Details

**Architecture:** YOLOv8 Nano (Fastest)
- **Input Size:** 640×640 pixels
- **Classes:** 4 (normal, blur, distortion, noise)
- **Parameters:** ~3.2M
- **Inference Speed:** ~5-10ms on GPU

**Performance:**
- Train/Val/Test splits: 70%/15%/15%
- Augmentation: 3x (rotation, flip, brightness, blur, noise)
- Data: Synthetic dental images

---

## ⚠️ Troubleshooting

### Issue: CUDA out of memory
```bash
# Reduce batch size in config.yaml
batch_size: 8  # from 16
```

### Issue: No images found
```bash
# Run data prep first
python src/dataset_prep.py
```

### Issue: Model not found
```bash
# Ensure training completed
python src/train.py
```

### Issue: Streamlit errors
```bash
# Clear cache
rm -r ~/.streamlit/
streamlit run dashboard/app.py
```

---

## 📈 Performance Tips

1. **Faster inference:** Use YOLOv8n (already default)
2. **Better accuracy:** Increase image_size to 800 or 1024
3. **Faster training:** Reduce epochs to 30
4. **More data:** Increase augmentation_factor in dataset_prep.py

---

## 🔗 Integration Points

- **Database:** Can integrate with patient management systems
- **DICOM:** Support for medical image format
- **LIS:** Connect to Lab Information Systems
- **EHR:** Electronic Health Record integration
- **Cloud:** Export to cloud storage

---

## 📞 Support

- Check logs: `dental_ai.log`
- See detailed README.md for architecture
- Adjust config.yaml for your setup

---

## 🎓 Next Steps

1. ✅ Run `python main.py` - complete demo
2. ✅ Open `streamlit run dashboard/app.py` - use interface
3. ✅ Upload your dental images
4. ✅ Generate patient reports
5. ✅ Deploy to production

---

## 📝 Notes

- First run will download pretrained YOLOv8 weights (~100MB)
- Training on CPU is slow; GPU recommended
- Sample dataset created if no data provided
- All outputs saved to `results/`, `reports/`, `captured/`

Enjoy your dental AI system! 🦷✨
