# Dataset Directory

This directory contains dental imaging datasets in various stages of processing.

## Structure

### raw/
- **Purpose:** Store original dental images (DICOM, JPG, PNG)
- **Format:** Supported formats: `.jpg`, `.png`, `.dcm` (DICOM)
- **Usage:** Place your raw dental images here before processing

Example structure:
```
raw/
├── patient_001/
│   ├── image_normal_001.jpg
│   ├── image_distortion_001.jpg
│   └── ...
├── patient_002/
│   └── ...
└── ...
```

### processed/
- **Purpose:** Store preprocessed and normalized images
- **Contents:** Output from `dataset_prep.py` during normalization step
- **Format:** PNG files, normalized to 640×640 pixels
- **Auto-generated:** Run `python src/dataset_prep.py` to populate

### splits/
- **Purpose:** Store train/val/test dataset splits
- **Structure:**
  ```
  splits/
  ├── train/
  │   ├── image_000000.png
  │   ├── image_000001.png
  │   └── labels.csv
  ├── val/
  │   └── ...
  └── test/
      └── ...
  ```
- **Auto-generated:** Created during data preparation pipeline

## Quick Start

1. **Add Raw Data:**
   ```bash
   # Place your dental images in dataset/raw/
   cp your_images/*.jpg dataset/raw/
   ```

2. **Prepare Dataset:**
   ```bash
   python src/dataset_prep.py
   ```
   This will:
   - Load and validate images
   - Normalize to 640×640
   - Apply augmentation
   - Create train/val/test splits
   - Save to splits/ directory

3. **Verify Processing:**
   ```bash
   ls dataset/splits/train/
   ls dataset/splits/val/
   ls dataset/splits/test/
   ```

## Data Requirements

### Image Format
- Supported: JPG, PNG, DICOM
- Recommended: 640×640 or larger (will be resized)
- Color: RGB or Grayscale (converted to RGB)

### Annotation Format
- Images should be named following pattern: `image_[class]_[number].jpg`
- Supported classes: `normal`, `blur`, `distortion`, `noise`
- Example: `image_distortion_001.jpg`

### Minimum Dataset Size
- Recommended: 100+ images per class
- Minimum: 10+ images per class (for demo)
- Test set: At least 5-10 images

## Example Data

To create a sample dataset for testing:
```bash
python -c "from src.dataset_prep import create_sample_dataset; create_sample_dataset()"
```

This generates synthetic dental images for all classes.

## File Statistics

After running `dataset_prep.py`:
- Each image: ~1-3 MB (PNG format)
- 100 images: ~150-300 MB
- Full pipeline with augmentation: ~500-1000 MB

## Notes

- **Backup:** Always backup your raw data
- **Augmentation:** Applied during training (not stored separately)
- **Privacy:** Ensure proper anonymization of patient data
- **Storage:** Processed data can be regenerated from raw data

## Troubleshooting

### Issue: "No images found"
```bash
# Check if raw directory is empty
ls -la dataset/raw/
# Place images in raw/ directory
```

### Issue: "Invalid image format"
```bash
# Convert DICOM to JPG
# Ensure all images are readable
file dataset/raw/*
```

### Issue: "Memory error during augmentation"
```yaml
# In config.yaml, reduce augmentation_factor:
augmentation_factor: 2  # from 3
```

## Next Steps

1. Add your dental images to `raw/`
2. Run dataset preparation: `python src/dataset_prep.py`
3. Verify splits in `splits/`
4. Train model: `python src/train.py`
5. Analyze results: See notebooks/eda.ipynb

---

For more information, see [QUICKSTART.md](../QUICKSTART.md) and [README.md](../README.md)
