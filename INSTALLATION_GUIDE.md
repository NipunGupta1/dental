# Installation Guide - Dental AI Pipeline

## ✅ Installation Complete!

All dependencies have been successfully installed using binary wheels to avoid compilation issues.

### Installed Packages (51 total)

**Core ML Libraries:**
- ✅ PyTorch 2.11.0 with CUDA support
- ✅ Ultralytics YOLOv8 8.4.41
- ✅ OpenCV 4.13.0 (with headless version)
- ✅ NumPy 2.4.4
- ✅ Pandas 3.0.2
- ✅ Scikit-learn 1.8.0
- ✅ SciPy 1.17.1

**Visualization & Reporting:**
- ✅ Matplotlib 3.10.9
- ✅ Seaborn 0.13.2
- ✅ Pillow 12.2.0
- ✅ ReportLab 4.4.10

**Web Framework:**
- ✅ Streamlit 1.56.0
- ✅ Flask 3.1.3

**Data Processing:**
- ✅ Albumentations 2.0.8 (augmentation)
- ✅ Polars 1.40.1 (fast data operations)

**Hardware Integration:**
- ✅ PySerial 3.5
- ✅ Requests 2.33.1

**Configuration & Testing:**
- ✅ PyYAML 6.0.3
- ✅ Pytest 9.0.3
- ✅ Python-dotenv 1.2.2

---

## 🚀 Quick Start (After Installation)

### 1. Verify Installation
```bash
cd e:\major_project\app22
venv\Scripts\activate
python -c "import torch; import streamlit; print('✅ Ready to go!')"
```

### 2. Run Complete Pipeline
```bash
python main.py
```

### 3. Launch Dashboard
```bash
streamlit run dashboard/app.py
```

### 4. Run Tests
```bash
pytest tests/test_pipeline.py -v
```

---

## 🔧 Troubleshooting

### Issue: "ModuleNotFoundError: No module named..."

**Solution:** Ensure virtual environment is activated
```bash
cd e:\major_project\app22
venv\Scripts\activate
```

### Issue: CUDA not detected (but that's okay!)

**Solution:** PyTorch will automatically fall back to CPU
- For GPU: Install CUDA 12.1+ from NVIDIA (optional)
- CPU mode still works fine for demo

### Issue: Streamlit won't start

**Solution:** Clear cache and try again
```bash
streamlit run dashboard/app.py --logger.level=debug
```

### Issue: Port 8501 already in use

**Solution:** Specify different port
```bash
streamlit run dashboard/app.py --server.port 8502
```

### Issue: Out of memory errors

**Solution:** Reduce batch size in `config.yaml`
```yaml
training:
  batch_size: 8  # from 16
```

---

## 📊 System Requirements

### Minimum Specs:
- **OS:** Windows 10+, macOS 11+, Linux (Ubuntu 18.04+)
- **Python:** 3.9, 3.10, 3.11, 3.12, or 3.13
- **RAM:** 8GB (16GB recommended)
- **Disk:** 10GB free (including model weights)

### Recommended Specs:
- **GPU:** NVIDIA (CUDA 12.1+) or AMD (ROCm)
- **RAM:** 16GB+
- **Disk:** 20GB+ SSD
- **Processor:** Intel i7/i9 or AMD Ryzen 7+

---

## 🎯 Environment Verification

### Check Python Version
```bash
python --version
# Should be 3.9 or higher
```

### Check Virtual Environment
```bash
where python
# Should show: e:\major_project\app22\venv\Scripts\python.exe
```

### Check Key Packages
```bash
python -c "import torch; print(f'PyTorch: {torch.__version__}')"
python -c "import cv2; print(f'OpenCV: {cv2.__version__}')"
python -c "import pandas; print(f'Pandas: {pandas.__version__}')"
python -c "import streamlit; print(f'Streamlit: {streamlit.__version__}')"
```

---

## 📦 Package Installation Method

This project uses **binary-only wheels** to avoid build errors:
- No compilation needed
- No MSVC++ compiler required
- No MinGW/GCC issues
- Fast installation (pre-built binaries)

### Why Binary Wheels?
- ✅ Faster installation
- ✅ No compiler dependencies
- ✅ More reliable on Windows
- ✅ Better for CI/CD

---

## 🔄 Updating Packages (Advanced)

### Update all packages (use with caution):
```bash
pip install --upgrade -r requirements.txt
```

### Update specific package:
```bash
pip install --upgrade streamlit
```

### Check outdated packages:
```bash
pip list --outdated
```

---

## 💾 Dependency Freeze

Requirements are pinned to specific versions for reproducibility:

**To update requirements.txt:**
```bash
pip freeze > requirements_new.txt
```

**To see what's installed:**
```bash
pip list
```

---

## 🚨 Common Issues & Solutions

| Issue | Solution |
|-------|----------|
| `pip: command not found` | Activate venv: `venv\Scripts\activate` |
| `ModuleNotFoundError` | Ensure venv is activated |
| `CUDA not available` | CPU mode auto-enabled, or install CUDA 12.1+ |
| `Port 8501 in use` | Use: `streamlit run dashboard/app.py --server.port 8502` |
| `Out of memory` | Reduce batch size in config.yaml |
| `Permission denied` | Run terminal as Administrator |

---

## 📚 Next Steps

1. ✅ **Installation verified** - All packages loaded
2. 📖 **Read QUICKSTART.md** - 5-minute setup guide
3. 🚀 **Run the pipeline** - `python main.py`
4. 🎨 **Launch dashboard** - `streamlit run dashboard/app.py`
5. 📓 **Explore notebooks** - `jupyter notebook notebooks/`

---

## 📞 Support

### If Installation Fails:

1. **Check Python version:** Should be 3.9+
2. **Check internet:** Dependencies need to download
3. **Check disk space:** Need ~10GB free
4. **Check firewall:** May block pip downloads
5. **Try again:** `pip install --retry 5 -r requirements.txt`

### Diagnostic Commands:
```bash
# Check Python
python --version

# Check venv
where python

# Check packages
pip list | findstr torch

# Check disk space
dir e:\ /s

# Check system info
systeminfo
```

---

## ✨ What's Next?

Once installation is complete:

```bash
# 1. Run full pipeline (data → train → infer → report)
python main.py

# 2. Open web dashboard
streamlit run dashboard/app.py

# 3. Explore data with notebooks
jupyter notebook notebooks/eda.ipynb

# 4. Run tests
pytest tests/test_pipeline.py -v
```

---

## 🎓 Learning Resources

- **PyTorch:** https://pytorch.org/tutorials/
- **YOLOv8:** https://docs.ultralytics.com/
- **Streamlit:** https://docs.streamlit.io/
- **Scikit-learn:** https://scikit-learn.org/stable/

---

**Installation Status: ✅ COMPLETE**

All 51 packages successfully installed with binary wheels.
Ready to run the dental AI pipeline!

Happy coding! 🦷✨
