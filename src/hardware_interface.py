import serial
import json
import logging
from pathlib import Path
from datetime import datetime
from typing import Optional, Dict, Any
import time
import threading

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


class SerialDeviceInterface:
    """Interface for serial-based dental devices."""
    
    def __init__(self, port='COM3', baudrate=115200, timeout=1):
        """Initialize serial connection."""
        self.port = port
        self.baudrate = baudrate
        self.timeout = timeout
        self.serial_conn = None
        self.is_connected = False
        self.device_info = {}
    
    def connect(self):
        """Establish serial connection."""
        try:
            self.serial_conn = serial.Serial(
                port=self.port,
                baudrate=self.baudrate,
                timeout=self.timeout,
                bytesize=serial.EIGHTBITS,
                parity=serial.PARITY_NONE,
                stopbits=serial.STOPBITS_ONE
            )
            self.is_connected = True
            logger.info(f"Connected to device on {self.port}")
            return True
        except Exception as e:
            logger.error(f"Connection error: {e}")
            return False
    
    def disconnect(self):
        """Close serial connection."""
        if self.serial_conn:
            self.serial_conn.close()
            self.is_connected = False
            logger.info("Device disconnected")
    
    def write_command(self, command: str) -> bool:
        """Send command to device."""
        if not self.is_connected:
            logger.error("Device not connected")
            return False
        
        try:
            cmd_bytes = (command + '\n').encode('utf-8')
            self.serial_conn.write(cmd_bytes)
            logger.debug(f"Command sent: {command}")
            return True
        except Exception as e:
            logger.error(f"Write error: {e}")
            return False
    
    def read_response(self, timeout=2.0) -> Optional[str]:
        """Read response from device."""
        if not self.is_connected:
            return None
        
        try:
            start_time = time.time()
            response = b''
            
            while time.time() - start_time < timeout:
                if self.serial_conn.in_waiting:
                    response += self.serial_conn.read(1)
                    if response.endswith(b'\n'):
                        break
            
            return response.decode('utf-8').strip()
        except Exception as e:
            logger.error(f"Read error: {e}")
            return None
    
    def get_device_info(self) -> Dict[str, Any]:
        """Query device information."""
        if self.write_command("INFO"):
            response = self.read_response()
            if response:
                try:
                    self.device_info = json.loads(response)
                    return self.device_info
                except:
                    self.device_info = {'raw': response}
                    return self.device_info
        return {}
    
    def start_capture(self) -> bool:
        """Start image capture."""
        return self.write_command("START_CAPTURE")
    
    def stop_capture(self) -> bool:
        """Stop image capture."""
        return self.write_command("STOP_CAPTURE")
    
    def trigger_image(self) -> bool:
        """Trigger single image capture."""
        return self.write_command("TRIGGER")


class NetworkDeviceInterface:
    """Interface for WiFi/Ethernet-based dental devices."""
    
    def __init__(self, host='192.168.1.100', port=8000):
        """Initialize network connection."""
        self.host = host
        self.port = port
        self.is_connected = False
        self.device_info = {}
    
    def connect(self):
        """Establish network connection."""
        try:
            import socket
            self.socket = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
            self.socket.connect((self.host, self.port))
            self.is_connected = True
            logger.info(f"Connected to device at {self.host}:{self.port}")
            return True
        except Exception as e:
            logger.error(f"Connection error: {e}")
            return False
    
    def disconnect(self):
        """Close network connection."""
        if hasattr(self, 'socket'):
            self.socket.close()
            self.is_connected = False
            logger.info("Device disconnected")
    
    def send_request(self, command: str, payload: Dict = None) -> Optional[Dict]:
        """Send JSON request to device."""
        if not self.is_connected:
            logger.error("Device not connected")
            return None
        
        try:
            request = {
                'command': command,
                'timestamp': datetime.now().isoformat(),
                'payload': payload or {}
            }
            
            request_json = json.dumps(request)
            self.socket.sendall(request_json.encode('utf-8') + b'\n')
            
            # Read response
            response_data = self.socket.recv(4096).decode('utf-8')
            response = json.loads(response_data)
            
            logger.debug(f"Response: {response}")
            return response
        except Exception as e:
            logger.error(f"Request error: {e}")
            return None


class DentalDeviceManager:
    """Unified interface for dental imaging devices."""
    
    def __init__(self, device_type='serial', **kwargs):
        """
        Initialize device manager.
        
        Args:
            device_type: 'serial' or 'network'
            **kwargs: Device-specific parameters
        """
        self.device_type = device_type
        self.device = None
        self.capture_history = []
        self.device_status = 'disconnected'
        
        if device_type == 'serial':
            self.device = SerialDeviceInterface(**kwargs)
        elif device_type == 'network':
            self.device = NetworkDeviceInterface(**kwargs)
        else:
            logger.error(f"Unknown device type: {device_type}")
    
    def connect(self) -> bool:
        """Connect to device."""
        if self.device and self.device.connect():
            self.device_status = 'connected'
            return True
        self.device_status = 'failed'
        return False
    
    def disconnect(self):
        """Disconnect from device."""
        if self.device:
            self.device.disconnect()
            self.device_status = 'disconnected'
    
    def get_status(self) -> Dict[str, Any]:
        """Get device status."""
        return {
            'device_type': self.device_type,
            'status': self.device_status,
            'is_connected': self.device.is_connected if self.device else False,
            'device_info': self.device.device_info if self.device else {},
            'captures': len(self.capture_history)
        }
    
    def capture_image(self, save_path: Optional[str] = None) -> Optional[str]:
        """
        Capture image from device.
        
        Args:
            save_path: Path to save captured image
            
        Returns:
            Path to saved image or None
        """
        if not self.device or not self.device.is_connected:
            logger.error("Device not connected")
            return None
        
        try:
            if self.device_type == 'serial':
                # Trigger capture
                if not self.device.trigger_image():
                    return None
                
                # Wait for image data
                time.sleep(0.5)
                response = self.device.read_response(timeout=5.0)
                
                if response and response.startswith('IMAGE_DATA'):
                    # Parse image data
                    # This would depend on your device protocol
                    logger.info("Image data received from device")
            
            elif self.device_type == 'network':
                # Request image
                response = self.device.send_request('CAPTURE', {
                    'resolution': 'high',
                    'format': 'jpeg'
                })
                
                if response and response.get('status') == 'success':
                    image_data = response.get('image_data')
                    
                    if save_path and image_data:
                        # Save image
                        Path(save_path).parent.mkdir(parents=True, exist_ok=True)
                        with open(save_path, 'wb') as f:
                            f.write(image_data)
                        
                        logger.info(f"Image saved: {save_path}")
                        
                        # Log capture
                        self.capture_history.append({
                            'timestamp': datetime.now().isoformat(),
                            'path': save_path,
                            'device': self.device_type
                        })
                        
                        return save_path
            
            logger.warning("Failed to capture image")
            return None
        
        except Exception as e:
            logger.error(f"Capture error: {e}")
            return None
    
    def stream_images(self, callback, duration=60):
        """
        Stream images from device.
        
        Args:
            callback: Function to call with each image
            duration: Streaming duration in seconds
        """
        logger.info(f"Starting image stream for {duration}s")
        
        start_time = time.time()
        while time.time() - start_time < duration:
            try:
                image_path = self.capture_image(
                    save_path=f"captured/stream_{int(time.time())}.jpg"
                )
                
                if image_path:
                    callback(image_path)
                
                time.sleep(1)  # 1 second between captures
            
            except Exception as e:
                logger.error(f"Stream error: {e}")
                break
        
        logger.info("Image stream stopped")
    
    def save_capture_log(self, output_file='capture_log.json'):
        """Save capture history."""
        with open(output_file, 'w') as f:
            json.dump(self.capture_history, f, indent=2)
        logger.info(f"Capture log saved: {output_file}")


def demo_device_interface():
    """Demo device interface."""
    logger.info("Starting device interface demo...")
    
    # Create device manager
    manager = DentalDeviceManager(device_type='serial', port='COM3')
    
    # Simulate connection (will fail if device not present)
    if manager.connect():
        logger.info("Connected to dental device")
        
        # Get device info
        status = manager.get_status()
        logger.info(f"Device status: {json.dumps(status, indent=2)}")
        
        # Try to capture
        image_path = manager.capture_image(save_path='captured/device_image.jpg')
        
        # Disconnect
        manager.disconnect()
    else:
        logger.warning("Could not connect to device (normal if device not present)")
        logger.info("Device interface simulation complete")


if __name__ == '__main__':
    demo_device_interface()
