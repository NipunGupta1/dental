"""Dashboard configuration."""

# App settings
APP_NAME = "Dental AI Analysis Dashboard"
APP_VERSION = "1.0.0"
DEBUG = False

# Model settings
DEFAULT_CONFIDENCE = 0.5
DEFAULT_IMAGE_SIZE = 640

# UI settings
SIDEBAR_WIDTH = 300
MAX_UPLOAD_SIZE = 100 * 1024 * 1024  # 100MB

# Color scheme
PRIMARY_COLOR = "#1f4788"
SECONDARY_COLOR = "#2d5fa3"
SUCCESS_COLOR = "#388e3c"
WARNING_COLOR = "#f57c00"
ERROR_COLOR = "#d32f2f"

# Paths
UPLOAD_DIR = "uploads"
RESULTS_DIR = "results"
REPORTS_DIR = "reports"
LOGS_DIR = "logs"

# Features
ENABLE_HARDWARE = True
ENABLE_REPORTS = True
ENABLE_GRADCAM = True
ENABLE_BATCH_PROCESSING = True
