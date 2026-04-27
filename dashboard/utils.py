"""Dashboard utilities and helpers."""

import cv2
import numpy as np
from pathlib import Path
import json
from datetime import datetime


def format_file_size(bytes_size):
    """Format bytes to human readable size."""
    for unit in ['B', 'KB', 'MB', 'GB']:
        if bytes_size < 1024:
            return f"{bytes_size:.1f}{unit}"
        bytes_size /= 1024
    return f"{bytes_size:.1f}TB"


def get_image_stats(image_path):
    """Get image statistics."""
    image = cv2.imread(image_path)
    if image is None:
        return None
    
    return {
        'shape': image.shape,
        'dtype': str(image.dtype),
        'min': image.min(),
        'max': image.max(),
        'mean': image.mean(),
        'std': image.std()
    }


def create_thumbnail(image_path, size=(200, 200)):
    """Create image thumbnail."""
    image = cv2.imread(image_path)
    if image is None:
        return None
    
    thumbnail = cv2.resize(image, size)
    return thumbnail


def save_inference_results(results, output_file='results.json'):
    """Save inference results to JSON."""
    # Convert numpy arrays to lists
    def convert_to_serializable(obj):
        if isinstance(obj, np.ndarray):
            return obj.tolist()
        elif isinstance(obj, np.integer):
            return int(obj)
        elif isinstance(obj, np.floating):
            return float(obj)
        elif isinstance(obj, dict):
            return {k: convert_to_serializable(v) for k, v in obj.items()}
        elif isinstance(obj, list):
            return [convert_to_serializable(item) for item in obj]
        return obj
    
    serializable_results = convert_to_serializable(results)
    
    with open(output_file, 'w') as f:
        json.dump(serializable_results, f, indent=2)


def load_inference_results(input_file):
    """Load inference results from JSON."""
    with open(input_file, 'r') as f:
        return json.load(f)
