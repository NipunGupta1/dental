import pytest
import numpy as np
import cv2
from pathlib import Path
import sys
import tempfile

sys.path.insert(0, str(Path(__file__).parent.parent / 'src'))

from dataset_prep import DatasetPreparator
from predict import DentalInference
from pdf_report import DentalReportGenerator
from hardware_interface import DentalDeviceManager


class TestDatasetPreparation:
    """Test dataset preparation pipeline."""
    
    def test_dataset_preparator_initialization(self):
        """Test preparator initialization."""
        preparator = DatasetPreparator()
        assert preparator is not None
        assert preparator.raw_dir is not None
        assert preparator.processed_dir is not None
    
    def test_image_normalization(self):
        """Test image normalization."""
        preparator = DatasetPreparator()
        
        # Create test image
        test_img = np.random.randint(0, 256, (100, 100, 3), dtype=np.uint8)
        images = [test_img]
        
        normalized = preparator.normalize_images(images)
        
        assert len(normalized) == 1
        assert normalized[0].shape == (640, 640, 3)
        assert normalized[0].max() <= 1.0
        assert normalized[0].min() >= 0.0
    
    def test_train_val_test_split(self):
        """Test dataset splitting."""
        preparator = DatasetPreparator()
        
        # Create test data
        images = [np.random.rand(640, 640, 3) for _ in range(100)]
        labels = ['normal'] * 50 + ['distortion'] * 50
        
        splits = preparator.create_train_val_test_split(images, labels)
        
        assert 'train' in splits
        assert 'val' in splits
        assert 'test' in splits
        
        train_size, train_labels = splits['train']
        assert len(train_size) == 70
        assert 'normal' in train_labels and 'distortion' in train_labels


class TestInference:
    """Test inference pipeline."""
    
    def test_inference_initialization(self):
        """Test inference model initialization."""
        inference = DentalInference()
        assert inference is not None
        assert inference.device is not None
        assert inference.severity_map is not None
    
    def test_image_preprocessing(self):
        """Test image preprocessing."""
        inference = DentalInference()
        
        # Create test image
        test_img = np.random.randint(0, 256, (480, 640, 3), dtype=np.uint8)
        cv2.imwrite('test_image.jpg', test_img)
        
        try:
            preprocessed, shape = inference.preprocess_image('test_image.jpg')
            
            assert preprocessed.shape == (640, 640, 3)
            assert shape == (480, 640, 3)
        finally:
            Path('test_image.jpg').unlink(missing_ok=True)
    
    def test_severity_calculation(self):
        """Test severity score calculation."""
        inference = DentalInference()
        
        # Test with no detections
        severity = inference._calculate_severity([], [])
        assert severity == 1.0
        
        # Test with detections
        classes = ['distortion', 'blur']
        confidences = [0.9, 0.8]
        severity = inference._calculate_severity(classes, confidences)
        assert 1 <= severity <= 10


class TestReportGeneration:
    """Test report generation."""
    
    def test_report_generator_initialization(self):
        """Test report generator initialization."""
        generator = DentalReportGenerator(
            patient_name="Test Patient",
            clinic_name="Test Clinic"
        )
        
        assert generator.patient_name == "Test Patient"
        assert generator.clinic_name == "Test Clinic"
    
    def test_severity_recommendations(self):
        """Test recommendation generation."""
        generator = DentalReportGenerator()
        
        # Normal severity
        recs = generator._create_recommendations(1.5)
        assert len(recs) > 0
        assert any('acceptable' in r.lower() for r in recs)
        
        # Critical severity
        recs = generator._create_recommendations(9.5)
        assert len(recs) > 0
        assert any('recapture' in r.lower() for r in recs)
    
    def test_summary_report_generation(self):
        """Test summary report generation."""
        generator = DentalReportGenerator()
        
        test_result = {
            'severity_score': 5.0,
            'detections': {
                'boxes': [[10, 10, 50, 50]],
                'class_names': ['distortion'],
                'confidences': [0.8]
            }
        }
        
        with tempfile.TemporaryDirectory() as tmpdir:
            output_path = f"{tmpdir}/test_report.txt"
            report_path = generator.generate_summary_report(test_result, output_path)
            
            assert Path(report_path).exists()
            
            with open(report_path, 'r') as f:
                content = f.read()
                assert 'DENTAL AI ANALYSIS REPORT' in content
                assert 'Severity Score' in content


class TestHardwareInterface:
    """Test hardware interface."""
    
    def test_device_manager_initialization(self):
        """Test device manager initialization."""
        manager = DentalDeviceManager(device_type='serial', port='COM3')
        
        assert manager is not None
        assert manager.device_type == 'serial'
        assert manager.device_status == 'disconnected'
    
    def test_device_status(self):
        """Test device status reporting."""
        manager = DentalDeviceManager(device_type='serial')
        status = manager.get_status()
        
        assert 'device_type' in status
        assert 'status' in status
        assert 'is_connected' in status


class TestFullPipeline:
    """Test complete pipeline integration."""
    
    def test_end_to_end_flow(self):
        """Test end-to-end pipeline."""
        # This would be an integration test
        # Requires all components working together
        pass


if __name__ == '__main__':
    pytest.main([__file__, '-v'])
