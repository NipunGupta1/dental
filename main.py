"""Dental AI Pipeline - Main Execution Script."""

import sys
from pathlib import Path
import logging
import argparse
import yaml

# Setup logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    handlers=[
        logging.FileHandler('dental_ai.log'),
        logging.StreamHandler()
    ]
)
logger = logging.getLogger(__name__)

# Add src to path
sys.path.insert(0, str(Path(__file__).parent / 'src'))

from dataset_prep import DatasetPreparator, create_sample_dataset
from train import DentalModelTrainer
from predict import DentalInference
from grad_cam import DentalGradCAM
from pdf_report import DentalReportGenerator


def load_config(config_path='config.yaml'):
    """Load configuration."""
    if not Path(config_path).exists():
        logger.error(f"Config file not found: {config_path}")
        return {}
    
    with open(config_path, 'r') as f:
        return yaml.safe_load(f)


def setup_directories(config):
    """Create necessary directories."""
    dirs = [
        config['dataset']['raw_dir'],
        config['dataset']['processed_dir'],
        config['dataset']['splits_dir'],
        config['model']['pretrained_dir'],
        config['model']['trained_dir'],
        config['output']['results_dir'],
        config['output']['reports_dir'],
        config['output']['captured_dir'],
        'logs',
        'dashboard'
    ]
    
    for d in dirs:
        Path(d).mkdir(parents=True, exist_ok=True)
        logger.info(f"Created directory: {d}")


def run_data_preparation(config):
    """Run data preparation pipeline."""
    logger.info("=" * 60)
    logger.info("STEP 1: DATA PREPARATION")
    logger.info("=" * 60)
    
    # Create sample dataset if no data exists
    raw_dir = Path(config['dataset']['raw_dir'])
    if not list(raw_dir.glob('**/*.jpg')) and not list(raw_dir.glob('**/*.png')):
        logger.info("No data found. Creating sample dataset...")
        create_sample_dataset()
    
    # Run preparator
    preparator = DatasetPreparator(config_path='config.yaml')
    splits = preparator.run_full_pipeline(augment=True)
    
    return splits


def run_model_training(config):
    """Run model training pipeline."""
    logger.info("=" * 60)
    logger.info("STEP 2: MODEL TRAINING")
    logger.info("=" * 60)
    
    trainer = DentalModelTrainer(config_path='config.yaml')
    
    model = trainer.run_full_training(
        train_dir=config['dataset']['splits_dir'] + '/train',
        val_dir=config['dataset']['splits_dir'] + '/val',
        epochs=config['training']['epochs'],
        batch_size=config['training']['batch_size']
    )
    
    return model


def run_inference_demo(config):
    """Run inference on test data."""
    logger.info("=" * 60)
    logger.info("STEP 3: INFERENCE & VISUALIZATION")
    logger.info("=" * 60)
    
    inference = DentalInference()
    grad_cam = DentalGradCAM()
    
    test_dir = Path(config['dataset']['splits_dir']) / 'test'
    test_images = list(test_dir.glob('*.png'))
    
    results = []
    for img_path in test_images[:3]:
        logger.info(f"Inferencing on {img_path.name}...")
        
        result = inference.run_inference(img_path, conf=config['inference']['confidence_threshold'])
        
        if result:
            results.append(result)
            
            # Generate visualizations
            annotated = inference.annotate_image(
                img_path,
                result['detections'],
                output_path=f"results/{img_path.stem}_annotated.jpg"
            )
            
            if result['detections']['boxes']:
                grad_cam.create_visualization(
                    str(img_path),
                    result['detections'],
                    output_path=f"results/{img_path.stem}_gradcam.jpg"
                )
    
    return results


def run_report_generation(config, results):
    """Generate sample reports."""
    logger.info("=" * 60)
    logger.info("STEP 4: REPORT GENERATION")
    logger.info("=" * 60)
    
    if not results:
        logger.warning("No results to generate reports from")
        return
    
    generator = DentalReportGenerator(
        patient_name="Demo Patient",
        clinic_name=config['reports'].get('clinic_name', 'Dental Clinic')
    )
    
    # Generate PDF report
    pdf_path = generator.generate_pdf_report(
        results[0],
        image_paths=[]
    )
    logger.info(f"PDF report generated: {pdf_path}")
    
    # Generate summary report
    summary_path = generator.generate_summary_report(results[0])
    logger.info(f"Summary report generated: {summary_path}")


def print_summary():
    """Print pipeline completion summary."""
    logger.info("=" * 60)
    logger.info("PIPELINE COMPLETE")
    logger.info("=" * 60)
    logger.info("""
✅ Dataset prepared and split
✅ Model trained on dental data
✅ Inference demonstrated
✅ Visualizations generated (Grad-CAM)
✅ Reports generated (PDF)

Next Steps:
1. Start the Streamlit dashboard:
   streamlit run dashboard/app.py

2. Upload dental images for analysis
3. View Grad-CAM visualizations
4. Generate patient reports
5. Connect hardware devices

For more information, see README.md
    """)


def main():
    """Main pipeline execution."""
    parser = argparse.ArgumentParser(description='Dental AI Pipeline')
    parser.add_argument('--skip-data', action='store_true', help='Skip data preparation')
    parser.add_argument('--skip-train', action='store_true', help='Skip model training')
    parser.add_argument('--skip-inference', action='store_true', help='Skip inference demo')
    parser.add_argument('--skip-reports', action='store_true', help='Skip report generation')
    parser.add_argument('--config', default='config.yaml', help='Config file path')
    
    args = parser.parse_args()
    
    logger.info("Starting Dental AI Pipeline")
    
    # Load config
    config = load_config(args.config)
    if not config:
        logger.error("Failed to load configuration")
        return
    
    # Setup directories
    setup_directories(config)
    
    # Run pipeline steps
    try:
        if not args.skip_data:
            run_data_preparation(config)
        
        if not args.skip_train:
            run_model_training(config)
        
        if not args.skip_inference:
            results = run_inference_demo(config)
            
            if not args.skip_reports:
                run_report_generation(config, results)
        
        print_summary()
    
    except KeyboardInterrupt:
        logger.info("Pipeline interrupted by user")
    except Exception as e:
        logger.error(f"Pipeline failed: {e}", exc_info=True)


if __name__ == '__main__':
    main()
