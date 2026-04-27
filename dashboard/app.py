import streamlit as st
import cv2
import numpy as np
from pathlib import Path
import sys
import os
from datetime import datetime
import json
import pandas as pd

# Add src to path
sys.path.insert(0, str(Path(__file__).parent.parent / 'src'))

from predict import DentalInference
from grad_cam import DentalGradCAM
from pdf_report import DentalReportGenerator
from hardware_interface import DentalDeviceManager

# Page config
st.set_page_config(
    page_title="Dental AI Dashboard",
    page_icon="🦷",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Custom CSS
st.markdown("""
<style>
    .main {
        padding: 0rem 0rem;
    }
    .header-container {
        background: linear-gradient(135deg, #1f4788 0%, #2d5fa3 100%);
        padding: 2rem;
        color: white;
        border-radius: 10px;
        margin-bottom: 2rem;
    }
    .metrics-container {
        display: flex;
        gap: 1rem;
        margin-bottom: 2rem;
    }
    .metric-card {
        background: #f0f2f6;
        padding: 1.5rem;
        border-radius: 8px;
        text-align: center;
    }
    .severity-critical { color: #d32f2f; font-weight: bold; }
    .severity-severe { color: #f57c00; font-weight: bold; }
    .severity-moderate { color: #fbc02d; font-weight: bold; }
    .severity-mild { color: #388e3c; font-weight: bold; }
    .severity-normal { color: #1976d2; font-weight: bold; }
</style>
""", unsafe_allow_html=True)

# Session state initialization
if 'inference_model' not in st.session_state:
    st.session_state.inference_model = None
if 'grad_cam_model' not in st.session_state:
    st.session_state.grad_cam_model = None
if 'device_manager' not in st.session_state:
    st.session_state.device_manager = None
if 'analysis_results' not in st.session_state:
    st.session_state.analysis_results = []


@st.cache_resource
def load_inference_model():
    """Load inference model (cached)."""
    return DentalInference()


@st.cache_resource
def load_grad_cam_model():
    """Load Grad-CAM model (cached)."""
    return DentalGradCAM()


def severity_badge(score):
    """Create severity badge."""
    if score <= 2:
        return f"<span class='severity-normal'>🟢 Normal ({score:.1f})</span>"
    elif score <= 4:
        return f"<span class='severity-mild'>🟡 Mild ({score:.1f})</span>"
    elif score <= 6:
        return f"<span class='severity-moderate'>🟠 Moderate ({score:.1f})</span>"
    elif score <= 8:
        return f"<span class='severity-severe'>🔴 Severe ({score:.1f})</span>"
    else:
        return f"<span class='severity-critical'>⛔ Critical ({score:.1f})</span>"


def main():
    """Main dashboard application."""
    
    # Header
    st.markdown("<div class='header-container'><h1>🦷 Dental AI Analysis Dashboard</h1><p>Automated dental image analysis with YOLOv8 detection</p></div>", 
                unsafe_allow_html=True)
    
    # Sidebar navigation
    with st.sidebar:
        st.title("Navigation")
        page = st.radio(
            "Select Page",
            ["📊 Dashboard", "🔍 Analysis", "📄 Reports", "🔌 Hardware", "⚙️ Settings"]
        )
    
    # Page: Dashboard
    if page == "📊 Dashboard":
        dashboard_page()
    
    # Page: Analysis
    elif page == "🔍 Analysis":
        analysis_page()
    
    # Page: Reports
    elif page == "📄 Reports":
        reports_page()
    
    # Page: Hardware
    elif page == "🔌 Hardware":
        hardware_page()
    
    # Page: Settings
    elif page == "⚙️ Settings":
        settings_page()


def dashboard_page():
    """Dashboard overview page."""
    st.header("Analysis Dashboard")
    
    col1, col2, col3, col4 = st.columns(4)
    
    with col1:
        st.metric("Total Analyses", len(st.session_state.analysis_results))
    
    with col2:
        if st.session_state.analysis_results:
            avg_severity = np.mean([r.get('severity_score', 0) for r in st.session_state.analysis_results])
            st.metric("Average Severity", f"{avg_severity:.1f}/10")
        else:
            st.metric("Average Severity", "—")
    
    with col3:
        st.metric("Model Status", "🟢 Ready")
    
    with col4:
        st.metric("GPU Available", "Yes" if next(iter([]), None) else "No")
    
    st.divider()
    
    # Recent analyses
    if st.session_state.analysis_results:
        st.subheader("Recent Analyses")
        
        df_data = []
        for result in st.session_state.analysis_results[-5:]:
            df_data.append({
                'Image': Path(result.get('image_path', '')).name,
                'Severity': f"{result.get('severity_score', 0):.1f}",
                'Detections': len(result.get('detections', {}).get('boxes', [])),
                'Timestamp': result.get('timestamp', '')
            })
        
        df = pd.DataFrame(df_data)
        st.dataframe(df, use_container_width=True)
    else:
        st.info("No analyses yet. Start with the Analysis tab.")


def analysis_page():
    """Image analysis page."""
    st.header("Image Analysis")
    
    # Load models
    inference_model = load_inference_model()
    grad_cam_model = load_grad_cam_model()
    
    # Image input
    col1, col2 = st.columns([2, 1])
    
    with col1:
        image_source = st.radio("Image Source", ["Upload", "Camera"])
    
    with col2:
        confidence_threshold = st.slider("Confidence", 0.0, 1.0, 0.5)
    
    image = None
    image_path = None
    
    # Get image
    if image_source == "Upload":
        uploaded = st.file_uploader("Upload dental image", type=['jpg', 'jpeg', 'png'])
        if uploaded:
            image = cv2.imdecode(np.frombuffer(uploaded.read(), np.uint8), cv2.IMREAD_COLOR)
            image_path = uploaded.name
    
    else:  # Camera
        camera = st.camera_input("Take photo")
        if camera:
            image = cv2.imdecode(np.frombuffer(camera.read(), np.uint8), cv2.IMREAD_COLOR)
            image_path = f"camera_{datetime.now().strftime('%Y%m%d_%H%M%S')}.jpg"
    
    if image is not None:
        # Run analysis
        if st.button("🚀 Analyze Image", use_container_width=True):
            with st.spinner("Analyzing image..."):
                try:
                    # Save temporary image
                    temp_path = f"temp_{datetime.now().timestamp()}.jpg"
                    cv2.imwrite(temp_path, image)
                    
                    # Run inference
                    result = inference_model.run_inference(temp_path, conf=confidence_threshold)
                    
                    if result:
                        st.session_state.analysis_results.append(result)
                        
                        # Display results
                        st.success("Analysis complete!")
                        
                        # Create tabs for results
                        tab1, tab2, tab3 = st.tabs(["Results", "Visualization", "Heatmap"])
                        
                        with tab1:
                            # Metrics
                            col1, col2, col3 = st.columns(3)
                            
                            with col1:
                                severity = result['severity_score']
                                st.markdown(f"### Severity Score\n{severity_badge(severity)}", 
                                           unsafe_allow_html=True)
                            
                            with col2:
                                detections = len(result['detections']['boxes'])
                                st.metric("Distortions Detected", detections)
                            
                            with col3:
                                if result['detections']['class_names']:
                                    classes = ', '.join(set(result['detections']['class_names']))
                                    st.metric("Issue Types", classes)
                            
                            # Detailed findings
                            st.subheader("Detailed Findings")
                            findings = format_findings(result)
                            st.write(findings)
                        
                        with tab2:
                            # Annotated image
                            if result['detections']['boxes']:
                                annotated = inference_model.annotate_image(
                                    temp_path,
                                    result['detections']
                                )
                                annotated_rgb = cv2.cvtColor(annotated, cv2.COLOR_BGR2RGB)
                                st.image(annotated_rgb, caption="Annotated Analysis")
                            else:
                                st.image(image[:, :, ::-1], caption="Original Image")
                                st.info("No distortions detected")
                        
                        with tab3:
                            # Grad-CAM heatmap
                            if result['detections']['boxes']:
                                with st.spinner("Generating heatmap..."):
                                    viz = grad_cam_model.create_visualization(
                                        temp_path,
                                        result['detections']
                                    )
                                    if viz is not None:
                                        st.image(viz, caption="Grad-CAM Heatmap")
                        
                        # Generate report
                        if st.button("📄 Generate PDF Report", use_container_width=True):
                            with st.spinner("Generating report..."):
                                generator = DentalReportGenerator(
                                    patient_name=st.session_state.get('patient_name', 'John Doe')
                                )
                                
                                pdf_path = generator.generate_pdf_report(
                                    result,
                                    image_paths=[temp_path]
                                )
                                
                                with open(pdf_path, 'rb') as f:
                                    st.download_button(
                                        label="📥 Download Report",
                                        data=f.read(),
                                        file_name=Path(pdf_path).name,
                                        mime="application/pdf"
                                    )
                        
                        # Cleanup
                        try:
                            Path(temp_path).unlink()
                        except:
                            pass
                    
                    else:
                        st.error("Analysis failed")
                
                except Exception as e:
                    st.error(f"Error: {str(e)}")


def reports_page():
    """PDF report generation page."""
    st.header("Reports")
    
    if not st.session_state.analysis_results:
        st.info("No analyses available. Complete an analysis first.")
        return
    
    st.subheader("Generate Patient Report")
    
    col1, col2 = st.columns(2)
    
    with col1:
        patient_name = st.text_input("Patient Name", "John Doe")
        st.session_state['patient_name'] = patient_name
    
    with col2:
        clinic_name = st.text_input("Clinic Name", "Dental Clinic")
    
    st.divider()
    
    # Report type
    report_type = st.radio("Report Type", ["Single Analysis", "Comprehensive"])
    
    if report_type == "Single Analysis":
        selected_idx = st.selectbox(
            "Select Analysis",
            range(len(st.session_state.analysis_results)),
            format_func=lambda i: f"{st.session_state.analysis_results[i]['image_path']}"
        )
        
        if st.button("Generate PDF", use_container_width=True):
            with st.spinner("Generating report..."):
                generator = DentalReportGenerator(
                    patient_name=patient_name,
                    clinic_name=clinic_name
                )
                
                result = st.session_state.analysis_results[selected_idx]
                pdf_path = generator.generate_pdf_report(result)
                
                with open(pdf_path, 'rb') as f:
                    st.download_button(
                        label="📥 Download PDF Report",
                        data=f.read(),
                        file_name=Path(pdf_path).name,
                        mime="application/pdf"
                    )
    
    else:  # Comprehensive
        if st.button("Generate Comprehensive Report", use_container_width=True):
            with st.spinner("Generating report..."):
                generator = DentalReportGenerator(
                    patient_name=patient_name,
                    clinic_name=clinic_name
                )
                
                pdf_path = generator.generate_pdf_report(
                    st.session_state.analysis_results
                )
                
                with open(pdf_path, 'rb') as f:
                    st.download_button(
                        label="📥 Download Comprehensive Report",
                        data=f.read(),
                        file_name=Path(pdf_path).name,
                        mime="application/pdf"
                    )


def hardware_page():
    """Hardware device integration page."""
    st.header("Hardware Device Connection")
    
    st.info("Connect dental imaging devices via Serial (USB) or Network (WiFi/Ethernet)")
    
    col1, col2 = st.columns(2)
    
    with col1:
        st.subheader("Serial Connection")
        
        port = st.text_input("COM Port", "COM3")
        baudrate = st.selectbox("Baud Rate", [9600, 57600, 115200], index=2)
        
        if st.button("🔌 Connect Serial Device", use_container_width=True):
            with st.spinner("Connecting..."):
                device_manager = DentalDeviceManager(
                    device_type='serial',
                    port=port,
                    baudrate=baudrate
                )
                
                if device_manager.connect():
                    st.session_state.device_manager = device_manager
                    st.success(f"Connected to {port}")
                else:
                    st.error(f"Failed to connect to {port}")
    
    with col2:
        st.subheader("Network Connection")
        
        host = st.text_input("Device IP", "192.168.1.100")
        net_port = st.number_input("Port", 1, 65535, 8000)
        
        if st.button("🌐 Connect Network Device", use_container_width=True):
            with st.spinner("Connecting..."):
                device_manager = DentalDeviceManager(
                    device_type='network',
                    host=host,
                    port=net_port
                )
                
                if device_manager.connect():
                    st.session_state.device_manager = device_manager
                    st.success(f"Connected to {host}:{net_port}")
                else:
                    st.error(f"Failed to connect to {host}:{net_port}")
    
    st.divider()
    
    # Device status
    if st.session_state.device_manager:
        device = st.session_state.device_manager
        status = device.get_status()
        
        st.subheader("Device Status")
        col1, col2, col3 = st.columns(3)
        
        with col1:
            st.metric("Status", status['status'])
        with col2:
            st.metric("Device Type", status['device_type'])
        with col3:
            st.metric("Captures", status['captures'])
        
        st.divider()
        
        # Capture controls
        st.subheader("Capture Controls")
        
        col1, col2 = st.columns(2)
        
        with col1:
            if st.button("📸 Capture Single Image", use_container_width=True):
                with st.spinner("Capturing..."):
                    image_path = device.capture_image(
                        save_path=f"captured/device_capture_{datetime.now().strftime('%Y%m%d_%H%M%S')}.jpg"
                    )
                    
                    if image_path:
                        st.success(f"Image captured: {image_path}")
                    else:
                        st.error("Capture failed")
        
        with col2:
            if st.button("🔌 Disconnect Device", use_container_width=True):
                device.disconnect()
                st.session_state.device_manager = None
                st.success("Device disconnected")
                st.rerun()
    
    else:
        st.info("No device connected. Use the connection options above.")


def settings_page():
    """Settings page."""
    st.header("Settings")
    
    col1, col2 = st.columns(2)
    
    with col1:
        st.subheader("Model Settings")
        
        conf_threshold = st.slider(
            "Default Confidence Threshold",
            0.0, 1.0, 0.5,
            help="Minimum confidence for detections"
        )
        
        img_size = st.selectbox(
            "Image Size",
            [480, 640, 800, 1024],
            index=1,
            help="Model input image size"
        )
    
    with col2:
        st.subheader("Report Settings")
        
        clinic_name = st.text_input("Default Clinic Name", "Dental Clinic")
        include_images = st.checkbox("Include images in PDF", value=True)
        include_heatmap = st.checkbox("Include Grad-CAM in PDF", value=True)
    
    st.divider()
    
    st.subheader("System Information")
    
    import torch
    
    info_cols = st.columns(3)
    
    with info_cols[0]:
        st.info(f"**PyTorch Version:** {torch.__version__}")
    
    with info_cols[1]:
        st.info(f"**CUDA Available:** {'Yes' if torch.cuda.is_available() else 'No'}")
    
    with info_cols[2]:
        st.info(f"**Device:** {'GPU' if torch.cuda.is_available() else 'CPU'}")
    
    # Storage
    st.subheader("Storage Usage")
    
    try:
        import shutil
        usage = shutil.disk_usage('.')
        used_pct = (usage.used / usage.total) * 100
        
        st.progress(used_pct / 100)
        st.caption(f"{used_pct:.1f}% used ({usage.used / (1024**3):.1f}GB / {usage.total / (1024**3):.1f}GB)")
    except:
        st.warning("Could not retrieve storage information")


def format_findings(result):
    """Format findings text."""
    severity = result['severity_score']
    
    if severity <= 2:
        severity_text = "✓ **Normal** - No significant distortions"
    elif severity <= 4:
        severity_text = "⚠ **Mild** - Minor distortions, routine follow-up recommended"
    elif severity <= 6:
        severity_text = "⚠ **Moderate** - Noticeable distortions detected"
    elif severity <= 8:
        severity_text = "🔴 **Severe** - Significant distortions, attention required"
    else:
        severity_text = "⛔ **Critical** - Major image quality issues"
    
    findings = f"**Severity Assessment:** {severity_text}\n\n"
    
    detections = result['detections']
    if detections['boxes']:
        findings += f"**Detected Issues:** {', '.join(set(detections['class_names']))}\n\n"
        findings += f"**Number of Distortion Regions:** {len(detections['boxes'])}\n\n"
        findings += f"**Confidence Scores:** {', '.join([f'{c:.2f}' for c in detections['confidences']])}"
    else:
        findings += "**No specific distortions detected** - Image quality is acceptable"
    
    return findings


if __name__ == '__main__':
    main()
