from reportlab.lib.pagesizes import letter, A4
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.units import inch
from reportlab.platypus import (
    SimpleDocTemplate, Table, TableStyle, Paragraph, 
    Spacer, PageBreak, Image as RLImage, KeepTogether
)
from reportlab.lib import colors
from reportlab.lib.enums import TA_CENTER, TA_LEFT, TA_RIGHT
import cv2
from pathlib import Path
from datetime import datetime
import logging
from PIL import Image
import io

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


class DentalReportGenerator:
    """Generate professional dental AI analysis reports."""
    
    def __init__(self, patient_id=None, patient_name="John Doe", clinic_name="Dental Clinic"):
        """Initialize report generator."""
        self.patient_id = patient_id or f"P{datetime.now().strftime('%Y%m%d%H%M%S')}"
        self.patient_name = patient_name
        self.clinic_name = clinic_name
        self.timestamp = datetime.now()
    
    def _create_header_table(self):
        """Create report header with clinic and patient info."""
        header_data = [
            [self.clinic_name, "", f"Date: {self.timestamp.strftime('%Y-%m-%d %H:%M')}"],
            ["", "", ""],
            ["Patient Name: " + self.patient_name, "", f"Patient ID: {self.patient_id}"],
        ]
        
        header_table = Table(header_data, colWidths=[2*inch, 2*inch, 2*inch])
        header_table.setStyle(TableStyle([
            ('FONT', (0, 0), (-1, 0), 'Helvetica-Bold', 14),
            ('FONT', (0, 2), (-1, 2), 'Helvetica', 11),
            ('ALIGN', (0, 0), (-1, 0), 'CENTER'),
            ('ALIGN', (2, 0), (2, 0), 'RIGHT'),
            ('ALIGN', (2, 2), (2, 2), 'RIGHT'),
            ('BOTTOMPADDING', (0, 0), (-1, 2), 12),
            ('LINEBELOW', (0, 2), (-1, 2), 1, colors.black),
        ]))
        
        return header_table
    
    def _create_analysis_summary(self, inference_results):
        """Create analysis summary section."""
        summary_data = []
        
        if isinstance(inference_results, list):
            for i, result in enumerate(inference_results, 1):
                summary_data.append([
                    f"Image {i}",
                    f"Severity: {result['severity_score']:.1f}/10",
                    f"Detections: {len(result['detections']['boxes'])}",
                ])
        else:
            summary_data.append([
                "Single Image Analysis",
                f"Severity: {inference_results['severity_score']:.1f}/10",
                f"Detections: {len(inference_results['detections']['boxes'])}",
            ])
        
        # Add summary row
        summary_data.insert(0, ["Image", "Overall Severity", "Distortion Count"])
        
        table = Table(summary_data, colWidths=[2*inch, 2*inch, 2*inch])
        table.setStyle(TableStyle([
            ('BACKGROUND', (0, 0), (-1, 0), colors.lightgrey),
            ('TEXTCOLOR', (0, 0), (-1, 0), colors.black),
            ('ALIGN', (0, 0), (-1, -1), 'CENTER'),
            ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
            ('FONTSIZE', (0, 0), (-1, 0), 12),
            ('BOTTOMPADDING', (0, 0), (-1, 0), 12),
            ('BACKGROUND', (0, 1), (-1, -1), colors.beige),
            ('GRID', (0, 0), (-1, -1), 1, colors.black),
        ]))
        
        return table
    
    def _create_findings_section(self, inference_results):
        """Create findings section with detected distortions."""
        findings = []
        
        def add_findings(result, image_num=None):
            detections = result['detections']
            severity = result['severity_score']
            
            # Severity interpretation
            if severity <= 2:
                severity_text = "Normal - No significant distortions detected"
            elif severity <= 4:
                severity_text = "Mild - Minor distortions, routine follow-up recommended"
            elif severity <= 6:
                severity_text = "Moderate - Noticeable distortions, review recommended"
            elif severity <= 8:
                severity_text = "Severe - Significant distortions detected, attention required"
            else:
                severity_text = "Critical - Major image quality issues, re-capture recommended"
            
            image_label = f"Image {image_num}: " if image_num else ""
            findings.append(f"• {image_label}Overall Assessment: {severity_text}")
            
            if detections['boxes']:
                findings.append(f"  - Detected Issues: {', '.join(set(detections['class_names']))}")
                findings.append(f"  - Distortion Regions: {len(detections['boxes'])}")
            else:
                findings.append("  - No specific distortions detected")
        
        if isinstance(inference_results, list):
            for i, result in enumerate(inference_results, 1):
                add_findings(result, i)
        else:
            add_findings(inference_results)
        
        findings_text = "\n".join(findings)
        return findings_text
    
    def _add_image_grid(self, story, image_paths, original_images=None, annotated_images=None):
        """Add images to report in grid format."""
        from reportlab.platypus import Paragraph
        
        story.append(Spacer(1, 0.2*inch))
        story.append(Paragraph("Analysis Images", getSampleStyleSheet()['Heading2']))
        story.append(Spacer(1, 0.1*inch))
        
        # Create image data for table
        image_data = []
        row = []
        
        for i, img_path in enumerate(image_paths[:4]):  # Max 4 images per page
            try:
                if isinstance(img_path, str):
                    img = Image.open(img_path)
                else:
                    img = img_path
                
                # Resize for report
                img_width = 2.5 * inch
                img_height = 2.5 * inch
                
                # Save to bytes
                img_bytes = io.BytesIO()
                img.save(img_bytes, format='PNG')
                img_bytes.seek(0)
                
                # Create RLImage
                rl_img = RLImage(img_bytes, width=img_width, height=img_height)
                row.append(rl_img)
                
                if len(row) == 2:
                    image_data.append(row)
                    row = []
            except Exception as e:
                logger.warning(f"Could not add image: {e}")
        
        if row:
            image_data.append(row)
        
        if image_data:
            table = Table(image_data, colWidths=[3*inch, 3*inch])
            table.setStyle(TableStyle([
                ('ALIGN', (0, 0), (-1, -1), 'CENTER'),
                ('VALIGN', (0, 0), (-1, -1), 'MIDDLE'),
                ('LEFTPADDING', (0, 0), (-1, -1), 10),
                ('RIGHTPADDING', (0, 0), (-1, -1), 10),
            ]))
            story.append(table)
    
    def _create_recommendations(self, severity_score):
        """Create recommendations based on severity."""
        recommendations = []
        
        if severity_score <= 2:
            recommendations.append("✓ Image quality is acceptable for diagnosis")
            recommendations.append("✓ No action required at this time")
        elif severity_score <= 4:
            recommendations.append("• Acceptable for clinical use")
            recommendations.append("• Consider re-capture if better clarity needed")
        elif severity_score <= 6:
            recommendations.append("⚠ Image quality compromised")
            recommendations.append("⚠ Recommend re-capture with improved technique")
        else:
            recommendations.append("✗ Image unsuitable for diagnosis")
            recommendations.append("✗ Re-capture required with calibration")
        
        return recommendations
    
    def generate_pdf_report(self, inference_results, output_path=None, 
                           image_paths=None):
        """
        Generate comprehensive PDF report.
        
        Args:
            inference_results: Inference result(s) from model
            output_path: Path to save PDF
            image_paths: List of image paths to include
            
        Returns:
            Path to generated PDF
        """
        if output_path is None:
            output_path = f"reports/dental_report_{self.patient_id}_{self.timestamp.strftime('%Y%m%d_%H%M%S')}.pdf"
        
        # Create output directory
        Path(output_path).parent.mkdir(parents=True, exist_ok=True)
        
        # Create PDF document
        doc = SimpleDocTemplate(output_path, pagesize=letter,
                               topMargin=0.5*inch, bottomMargin=0.5*inch,
                               leftMargin=0.75*inch, rightMargin=0.75*inch)
        
        story = []
        
        # Add header
        story.append(self._create_header_table())
        story.append(Spacer(1, 0.3*inch))
        
        # Add title
        title_style = ParagraphStyle(
            'CustomTitle',
            parent=getSampleStyleSheet()['Heading1'],
            fontSize=16,
            textColor=colors.HexColor('#1f4788'),
            spaceAfter=20,
        )
        story.append(Paragraph("Dental Image Analysis Report", title_style))
        story.append(Spacer(1, 0.2*inch))
        
        # Add summary table
        story.append(Paragraph("Analysis Summary", getSampleStyleSheet()['Heading2']))
        story.append(self._create_analysis_summary(inference_results))
        story.append(Spacer(1, 0.3*inch))
        
        # Add findings
        story.append(Paragraph("Findings", getSampleStyleSheet()['Heading2']))
        findings_text = self._create_findings_section(inference_results)
        for line in findings_text.split('\n'):
            story.append(Paragraph(line, getSampleStyleSheet()['Normal']))
        story.append(Spacer(1, 0.3*inch))
        
        # Add recommendations
        avg_severity = (
            inference_results['severity_score'] 
            if isinstance(inference_results, dict) 
            else sum(r['severity_score'] for r in inference_results) / len(inference_results)
        )
        
        story.append(Paragraph("Recommendations", getSampleStyleSheet()['Heading2']))
        recommendations = self._create_recommendations(avg_severity)
        for rec in recommendations:
            story.append(Paragraph(rec, getSampleStyleSheet()['Normal']))
        story.append(Spacer(1, 0.3*inch))
        
        # Add images if provided
        if image_paths:
            story.append(PageBreak())
            self._add_image_grid(story, image_paths)
        
        # Build PDF
        doc.build(story)
        logger.info(f"PDF report generated: {output_path}")
        
        return output_path
    
    def generate_summary_report(self, inference_results, output_path=None):
        """Generate lightweight summary report."""
        if output_path is None:
            output_path = f"reports/summary_{self.patient_id}.txt"
        
        Path(output_path).parent.mkdir(parents=True, exist_ok=True)
        
        with open(output_path, 'w') as f:
            f.write(f"{'='*60}\n")
            f.write(f"DENTAL AI ANALYSIS REPORT\n")
            f.write(f"{'='*60}\n\n")
            
            f.write(f"Patient Information:\n")
            f.write(f"  Name: {self.patient_name}\n")
            f.write(f"  ID: {self.patient_id}\n")
            f.write(f"  Clinic: {self.clinic_name}\n")
            f.write(f"  Date: {self.timestamp.strftime('%Y-%m-%d %H:%M:%S')}\n\n")
            
            f.write(f"Analysis Results:\n")
            if isinstance(inference_results, dict):
                f.write(f"  Severity Score: {inference_results['severity_score']:.1f}/10\n")
                f.write(f"  Detections: {len(inference_results['detections']['boxes'])}\n")
                f.write(f"  Classes: {', '.join(set(inference_results['detections']['class_names']))}\n")
            else:
                for i, result in enumerate(inference_results, 1):
                    f.write(f"  Image {i} Severity: {result['severity_score']:.1f}/10\n")
            
            f.write(f"\nFindings:\n")
            findings = self._create_findings_section(inference_results)
            f.write(findings + "\n")
            
            f.write(f"\n{'='*60}\n")
        
        logger.info(f"Summary report generated: {output_path}")
        return output_path


def demo_report_generation():
    """Demo report generation."""
    logger.info("Starting report generation demo...")
    
    from predict import DentalInference
    
    # Get inference
    inference = DentalInference()
    
    # Find test images
    test_images = list(Path('dataset/splits/test').glob('*.png'))
    
    if test_images:
        # Run inference
        results = []
        image_files = []
        for img_path in test_images[:2]:
            result = inference.run_inference(img_path)
            if result:
                results.append(result)
                image_files.append(str(img_path))
        
        if results:
            # Generate reports
            generator = DentalReportGenerator(
                patient_name="Sample Patient",
                clinic_name="Demo Dental Clinic"
            )
            
            # PDF report
            pdf_path = generator.generate_pdf_report(
                results[0] if len(results) == 1 else results,
                image_paths=image_files
            )
            
            # Summary report
            summary_path = generator.generate_summary_report(
                results[0] if len(results) == 1 else results
            )
            
            logger.info(f"Reports generated: {pdf_path}, {summary_path}")


if __name__ == '__main__':
    demo_report_generation()
