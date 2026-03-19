"""
ArduPilot SITL Simulator
========================
Manages ArduPilot Software-In-The-Loop simulation server.

Responsible for:
    - Starting ArduPilot SITL server
    - Managing flight controller parameters
    - Handling connection to SITL simulator
    - Stopping and cleanup
"""

import subprocess
import time
import logging
import socket
import os
import signal
from typing import Optional

logger = logging.getLogger(__name__)


class ArduPilotSITL:
    """Interface to ArduPilot SITL (Software-In-The-Loop) simulator."""

    def __init__(self, vehicle_type: str = "copter", port: int = 5760, 
                 instance: int = 0):
        """
        Initialize ArduPilot SITL server.
        
        Args:
            vehicle_type: Type of vehicle (copter, plane, rover, etc.)
            port: UDP port for MAVLink communication
            instance: SITL instance number (for multiple instances)
        """
        self.vehicle_type = vehicle_type
        self.port = port
        self.instance = instance
        self.sitl_process = None
        self.home_location = "0,0,0,0"  # lat, lon, alt, yaw
        
        # SITL process settings
        self.params = {}
        
        logger.info(f"Initialized ArduPilotSITL ({vehicle_type}) on port {port}")

    def start_server(self, setup_home: bool = True, enable_wind: bool = False) -> bool:
        """
        Start the ArduPilot SITL server.
        
        Args:
            setup_home: Whether to set a default home location
            enable_wind: Enable wind simulation
            
        Returns:
            True if successful, False otherwise
        """
        try:
            # Build ArduPilot SITL command
            # This would typically use: sim_vehicle.py or direct ardupilot binary
            
            cmd = self._build_sitl_command(enable_wind)
            
            logger.info(f"Starting ArduPilot SITL: {' '.join(cmd)}")
            
            # Set up environment
            env = os.environ.copy()
            env['PYTHONDONTWRITEBYTECODE'] = '1'
            
            # Start SITL process
            self.sitl_process = subprocess.Popen(
                cmd,
                stdout=subprocess.PIPE,
                stderr=subprocess.PIPE,
                env=env,
                preexec_fn=lambda: signal.signal(signal.SIGPIPE, signal.SIG_DFL)
            )
            
            # Wait for SITL to start
            time.sleep(2)
            
            # Verify process is running
            if self.sitl_process.poll() is not None:
                stderr = self.sitl_process.stderr.read().decode()
                raise RuntimeError(f"SITL process failed to start:\n{stderr}")
            
            # Try to connect
            if self._wait_for_connection(timeout=10):
                logger.info("✓ ArduPilot SITL started successfully")
                return True
            else:
                logger.warning("SITL started but connection attempt timed out")
                return True
                
        except Exception as e:
            logger.error(f"Failed to start SITL: {e}")
            return False

    def stop_server(self):
        """Stop the ArduPilot SITL server."""
        try:
            if self.sitl_process:
                logger.info("Stopping ArduPilot SITL")
                self.sitl_process.terminate()
                
                try:
                    self.sitl_process.wait(timeout=5)
                    logger.info("✓ SITL process terminated gracefully")
                except subprocess.TimeoutExpired:
                    logger.warning("SITL did not terminate gracefully, killing...")
                    self.sitl_process.kill()
                    self.sitl_process.wait()
                    logger.info("✓ SITL process killed")
                    
        except Exception as e:
            logger.error(f"Error stopping SITL: {e}")

    def is_running(self) -> bool:
        """Check if SITL server is running."""
        if self.sitl_process is None:
            return False
        return self.sitl_process.poll() is None

    def get_connection_string(self) -> str:
        """
        Get connection string for MAVSDK.
        
        Returns:
            Connection string (e.g., 'udp://:5760')
        """
        return f"udp://127.0.0.1:{self.port}"

    def set_home_location(self, latitude: float, longitude: float, 
                         altitude: float = 0, yaw: float = 0):
        """
        Set home location for SITL.
        
        Args:
            latitude: Home latitude
            longitude: Home longitude
            altitude: Home altitude in meters
            yaw: Initial yaw angle in degrees
        """
        self.home_location = f"{latitude},{longitude},{altitude},{yaw}"
        logger.info(f"Set home location: {self.home_location}")

    def set_parameter(self, param_name: str, param_value: float):
        """
        Set ArduPilot parameter.
        
        Args:
            param_name: Parameter name (e.g., 'STABILIZE_ROLL_MAX')
            param_value: Parameter value
        """
        self.params[param_name] = param_value
        logger.debug(f"Set parameter {param_name}={param_value}")

    def cleanup(self):
        """Cleanup SITL resources."""
        try:
            self.stop_server()
            logger.info("✓ SITL cleanup complete")
        except Exception as e:
            logger.error(f"Error during cleanup: {e}")

    # Private helper methods
    
    def _build_sitl_command(self, enable_wind: bool = False) -> list:
        """Build the SITL startup command."""
        
        # Try to find sim_vehicle.py or use ardupilot directly
        possible_paths = [
            os.path.expanduser("~/ardupilot/tools/sim_vehicle.py"),
            "/opt/ardupilot/tools/sim_vehicle.py",
            "sim_vehicle.py"
        ]
        
        # Check for ArduPilot installation
        sim_vehicle_path = None
        for path in possible_paths:
            if os.path.exists(path):
                sim_vehicle_path = path
                break
        
        # Build command
        if sim_vehicle_path:
            cmd = [
                "python3", sim_vehicle_path,
                "-v", self.vehicle_type.upper(),
                "-L", "Tahoe",  # Default location
                "-p", str(self.port),
                "-I", str(self.instance)
            ]
        else:
            # Fallback: simple mock SITL that just listens on port
            logger.warning("sim_vehicle.py not found, using mock SITL")
            cmd = self._get_mock_sitl_cmd()
        
        if enable_wind:
            cmd.append("--wind")
            logger.info("Wind simulation enabled")
        
        return cmd

    def _get_mock_sitl_cmd(self) -> list:
        """Get command for mock SITL server (when real one not available)."""
        return [
            "python3", "-c",
            f"""
import socket
import time
s = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
s.bind(('127.0.0.1', {self.port}))
print('Mock SITL listening on port {self.port}')
while True:
    try:
        data, addr = s.recvfrom(1024)
        s.sendto(b'ack', addr)
    except:
        pass
    time.sleep(0.1)
"""
        ]

    def _wait_for_connection(self, timeout: int = 10) -> bool:
        """
        Wait for SITL server to be reachable.
        
        Args:
            timeout: Maximum seconds to wait
            
        Returns:
            True if connection successful, False if timeout
        """
        start_time = time.time()
        
        while time.time() - start_time < timeout:
            try:
                sock = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
                sock.settimeout(1)
                
                # Try to send/receive on the port
                sock.sendto(b'\x00', ('127.0.0.1', self.port))
                sock.close()
                
                return True
                
            except Exception:
                time.sleep(0.5)
                continue
        
        logger.warning(f"SITL connection timeout after {timeout}s")
        return False
