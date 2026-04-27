# Notebooks Directory

This directory contains Jupyter notebooks for data exploration, model training analysis, and results visualization.

## Notebooks

### 1. eda.ipynb - Exploratory Data Analysis
**Purpose:** Understand and visualize your dental imaging dataset

**Sections:**
- Import libraries and setup
- Load and explore dataset
- Analyze class distribution
- Visualize sample images
- Calculate image statistics
- Preprocess and normalize
- Data augmentation visualization
- Create train/val/test splits
- Save processed dataset

**Usage:**
```bash
jupyter notebook notebooks/eda.ipynb
```

**Key Outputs:**
- Class distribution charts
- Sample images from each class
- Statistical analysis
- Augmentation examples
- Train/val/test split visualization

**Time to Complete:** ~15-20 minutes

---

### 2. results_analysis.ipynb - Training & Results Analysis
**Purpose:** Train YOLOv8 model and analyze inference results

**Sections:**
- Import libraries and setup
- Configure YOLOv8 model
- Train model (optional, skipped if pre-trained exists)
- Evaluate on test set
- Visualization of inference results
- Generate annotated images
- Grad-CAM visualization for explainability
- Generate PDF reports
- Performance metrics summary
- Next steps

**Usage:**
```bash
jupyter notebook notebooks/results_analysis.ipynb
```

**Key Outputs:**
- Training metrics and curves
- Severity score predictions
- Annotated images with detections
- Grad-CAM heatmaps
- PDF reports with analysis

**Time to Complete:** ~30-45 minutes

---

## Quick Start

### 1. Setup Environment
```bash
# Navigate to project directory
cd e:\major_project\app22

# Activate virtual environment
python -m venv venv
venv\Scripts\activate

# Install dependencies
pip install -r requirements.txt

# Install Jupyter
pip install jupyter jupyterlab
```

### 2. Run EDA Notebook
```bash
# Start Jupyter
jupyter notebook

# Open notebooks/eda.ipynb
# Run all cells (Kernel > Run All Cells)
```

### 3. Run Analysis Notebook
```bash
# Open notebooks/results_analysis.ipynb
# Run all cells
```

### 4. View Outputs
- Charts and visualizations displayed inline
- Reports saved to `reports/` directory
- Annotated images saved to `results/` directory

---

## Features

### EDA Notebook Features
✅ Automatic dataset loading
✅ Class balance analysis
✅ Image statistics
✅ Augmentation preview
✅ Train/val/test split visualization
✅ Data quality checks

### Results Analysis Notebook Features
✅ Model configuration
✅ Training pipeline (optional)
✅ Inference on test images
✅ Severity score calculation
✅ Bounding box visualization
✅ Grad-CAM heatmaps
✅ PDF report generation
✅ Performance metrics

---

## Data Requirements

### For EDA Notebook
1. Raw images in `dataset/raw/`
   - Supported formats: JPG, PNG
   - Recommended size: 640×640+
   - Minimum: 10+ images

### For Results Analysis Notebook
1. Prepared dataset (output from EDA)
2. Or run `python src/dataset_prep.py` first

---

## Outputs Generated

### From EDA Notebook
- Processed images in `dataset/processed/`
- Train/val/test splits in `dataset/splits/`
- Statistics and distributions (displayed)

### From Results Analysis Notebook
- Annotated images in `results/`
- PDF reports in `reports/`
- Performance summaries (displayed)
- Grad-CAM visualizations

---

## Interactive Features

### Cell Execution
- Run individual cells with `Shift+Enter`
- Run all cells with `Kernel > Run All Cells`
- Clear output with `Kernel > Restart & Clear Output`

### Customization
You can modify:
- Image paths
- Model parameters
- Augmentation techniques
- Report content
- Visualization settings

Example:
```python
# In any cell, modify parameters
epochs = 100  # Change from 50
batch_size = 8  # Change from 16
confidence_threshold = 0.7  # Change from 0.5
```

---

## Troubleshooting

### Issue: "No module named 'ultralytics'"
```bash
pip install ultralytics
```

### Issue: "CUDA out of memory"
In the notebook, modify:
```python
# Use CPU instead
device = torch.device('cpu')
```

### Issue: "No images found"
```bash
# Create sample dataset
python -c "from src.dataset_prep import create_sample_dataset; create_sample_dataset()"
```

### Issue: "Kernel dead" or "Out of memory"
```bash
# Restart kernel
Kernel > Restart & Clear Output
```

---

## Advanced Usage

### Create Custom Notebooks
You can create new notebooks by copying and modifying these templates.

### Batch Processing
To process multiple datasets:
```python
datasets = ['dataset1', 'dataset2', 'dataset3']
for dataset in datasets:
    # Modify paths and run analysis
    data_dir = f'../data/{dataset}'
```

### Scheduled Execution
Use `nbconvert` to run notebooks automatically:
```bash
jupyter nbconvert --to notebook --execute notebooks/eda.ipynb
```

---

## Best Practices

1. **Backup notebooks:** Version control your modifications
2. **Save results:** Export figures with `plt.savefig()`
3. **Document findings:** Add markdown cells with observations
4. **Clear output:** Before sharing notebooks
5. **Use comments:** Explain any custom code

---

## Next Steps

1. **Start with EDA:**
   - Run `notebooks/eda.ipynb`
   - Explore your data
   - Understand class distributions

2. **Then Analysis:**
   - Run `notebooks/results_analysis.ipynb`
   - Train or load model
   - Analyze predictions

3. **Deploy:**
   - Use trained model in `dashboard/app.py`
   - Or integrate into your system

---

## Performance Tips

### Faster Notebook Execution
```python
# Use subset of data
test_images = test_images[:5]  # Use first 5 images

# Skip visualizations
skip_plots = True  # Set flag
```

### Better Memory Usage
```python
# Clear variables
import gc
gc.collect()

# Close figures
plt.close('all')
```

---

## Resources

- **Jupyter Docs:** https://jupyter.org/
- **YOLOv8 Docs:** https://docs.ultralytics.com
- **Pandas Guide:** https://pandas.pydata.org/
- **Matplotlib Tutorial:** https://matplotlib.org/

---

For more information, see:
- [QUICKSTART.md](../QUICKSTART.md)
- [README.md](../README.md)
- [ARCHITECTURE.md](../ARCHITECTURE.md)
