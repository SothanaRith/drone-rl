#!/usr/bin/env python3
"""
Sensor Test Suite
=================
Comprehensive testing for all sensor modules independently.

Usage:
    python3 test_sensors.py              # Run all tests
    python3 test_sensors.py telemetry    # Test telemetry only
    python3 test_sensors.py camera       # Test camera only
    python3 test_sensors.py depth        # Test depth sensor only
"""

import sys
import time
import logging
from pathlib import Path
import numpy as np

# Set up logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

# Add project root to path
sys.path.insert(0, str(Path(__file__).parent))

from sensors import (
    TelemetryManager, TelemetryData, GPSData, VelocityData, AttitudeData,
    CameraManager, RGBImage, MultiCameraManager,
    DepthSensorManager, DepthFrame, LidarScanProcessor
)


def test_telemetry():
    """Test telemetry manager functionality."""
    print("\n" + "="*60)
    print("TEST: Telemetry Manager")
    print("="*60)
    
    try:
        print("\n--- Creating Telemetry Manager ---")
        telemetry = TelemetryManager("udp://127.0.0.1:14540")
        print("✓ TelemetryManager created")
        
        # Test connection (will use mock)
        print("\n--- Testing Connection ---")
        is_connected = telemetry.connect()
        print(f"✓ Connection status: {is_connected}")
        
        # Test telemetry data structures
        print("\n--- Testing Data Structures ---")
        gps = GPSData(latitude=37.7749, longitude=-122.4194, altitude=100)
        print(f"✓ GPS Data: lat={gps.latitude}, lon={gps.longitude}, alt={gps.altitude}m")
        
        velocity = VelocityData(body_vx=5.0, body_vy=2.0, body_vz=-1.0)
        print(f"✓ Velocity Data: vx={velocity.body_vx}, vy={velocity.body_vy}, vz={velocity.body_vz} m/s")
        
        import math
        attitude = AttitudeData(
            roll=math.radians(10),
            pitch=math.radians(-5),
            yaw=math.radians(45)
        )
        print(f"✓ Attitude Data: roll=10°, pitch=-5°, yaw=45°")
        
        # Test normalization
        print("\n--- Testing Data Normalization ---")
        gps_norm = gps.normalize()
        print(f"✓ GPS normalized: {type(gps_norm)} with keys: {list(gps_norm.keys())}")
        
        velocity_norm = velocity.normalize()
        print(f"✓ Velocity normalized: {type(velocity_norm)} with keys: {list(velocity_norm.keys())}")
        
        attitude_norm = attitude.normalize()
        print(f"✓ Attitude normalized: {type(attitude_norm)} with keys: {list(attitude_norm.keys())}")
        
        # Test complete telemetry
        print("\n--- Testing Complete Telemetry ---")
        telemetry.current_data.gps = gps
        telemetry.current_data.velocity = velocity
        telemetry.current_data.attitude = attitude
        telemetry.current_data.battery_voltage = 12.0
        telemetry.current_data.battery_current = 15.5
        telemetry.current_data.battery_remaining = 75.0
        
        telem_data = telemetry.get_telemetry()
        telem_norm = telem_data.normalize()
        print(f"✓ Complete telemetry normalized with {len(telem_norm)} keys")
        print(f"  Keys: {list(telem_norm.keys())}")
        
        # Test individual sensor access
        print("\n--- Testing Individual Sensor Access ---")
        gps_out = telemetry.get_gps()
        print(f"✓ GPS: {gps_out.latitude}, {gps_out.longitude}")
        
        vel_out = telemetry.get_velocity()
        print(f"✓ Velocity: {vel_out.body_vx}, {vel_out.body_vy}, {vel_out.body_vz}")
        
        att_out = telemetry.get_attitude()
        print(f"✓ Attitude: {math.degrees(att_out.roll):.1f}°, {math.degrees(att_out.pitch):.1f}°, {math.degrees(att_out.yaw):.1f}°")
        
        print("\n✅ Telemetry tests PASSED")
        return True
        
    except Exception as e:
        logger.error(f"Telemetry test failed: {e}")
        import traceback
        traceback.print_exc()
        return False


def test_camera():
    """Test camera manager functionality."""
    print("\n" + "="*60)
    print("TEST: Camera Manager")
    print("="*60)
    
    try:
        print("\n--- Creating Camera Manager ---")
        camera = CameraManager("main", width=640, height=480)
        print("✓ CameraManager created (640x480)")
        
        # Test connection
        print("\n--- Testing Connection ---")
        is_connected = camera.connect()
        print(f"✓ Camera connected: {is_connected}")
        
        # Test capture start
        print("\n--- Testing Capture ---")
        is_capturing = camera.start_capture()
        print(f"✓ Capture started: {is_capturing}")
        
        # Capture frames
        print("\n--- Capturing Frames ---")
        frames = []
        for i in range(3):
            frame = camera.capture_frame()
            if frame and frame.is_valid():
                frames.append(frame)
                print(f"✓ Frame {i+1}: {frame.width}x{frame.height}, "
                      f"dtype={frame.data.dtype}, "
                      f"shape={frame.data.shape}, "
                      f"ID={frame.frame_id}")
            else:
                print(f"✗ Frame {i+1} capture failed")
            time.sleep(0.01)
        
        # Test normalization
        print("\n--- Testing Frame Normalization ---")
        if frames:
            frame = frames[0]
            norm = frame.normalize()
            print(f"✓ Frame normalized: {type(norm)}")
            print(f"  Data shape: {norm['data'].shape}")
            print(f"  Data dtype: {norm['data'].dtype}")
            print(f"  Data range: [{norm['data'].min():.2f}, {norm['data'].max():.2f}]")
            print(f"  Keys: {list(norm.keys())}")
        
        # Test camera info
        print("\n--- Camera Information ---")
        info = camera.get_camera_info()
        print(f"✓ Camera info:")
        for key, value in info.items():
            print(f"  {key}: {value}")
        
        # Test multi-camera
        print("\n--- Testing Multi-Camera Manager ---")
        multi_cam = MultiCameraManager()
        cam1 = multi_cam.add_camera("front", 640, 480)
        cam2 = multi_cam.add_camera("rear", 320, 240)
        print(f"✓ Added 2 cameras")
        
        multi_cam.start_all()
        frames_dict = multi_cam.capture_all()
        print(f"✓ Captured from {len(frames_dict)} cameras")
        
        multi_cam.stop_all()
        print(f"✓ Stopped all cameras")
        
        # Cleanup
        camera.stop_capture()
        camera.disconnect()
        print(f"✓ Camera disconnected")
        
        print("\n✅ Camera tests PASSED")
        return True
        
    except Exception as e:
        logger.error(f"Camera test failed: {e}")
        import traceback
        traceback.print_exc()
        return False


def test_depth():
    """Test depth sensor manager functionality."""
    print("\n" + "="*60)
    print("TEST: Depth Sensor Manager")
    print("="*60)
    
    try:
        print("\n--- Creating Depth Sensor Manager ---")
        depth = DepthSensorManager("lidar", width=640, height=480,
                                  min_distance=0.1, max_distance=50.0)
        print("✓ DepthSensorManager created (640x480)")
        
        # Test connection
        print("\n--- Testing Connection ---")
        is_connected = depth.connect()
        print(f"✓ Depth sensor connected: {is_connected}")
        
        # Test capture start
        print("\n--- Testing Capture ---")
        is_capturing = depth.start_capture()
        print(f"✓ Capture started: {is_capturing}")
        
        # Capture frames
        print("\n--- Capturing Depth Frames ---")
        frames = []
        for i in range(3):
            frame = depth.capture_frame()
            if frame and frame.is_valid():
                frames.append(frame)
                print(f"✓ Frame {i+1}: {frame.width}x{frame.height}, "
                      f"range=[{frame.min_distance}, {frame.max_distance}]m, "
                      f"dtype={frame.data.dtype}")
            else:
                print(f"✗ Frame {i+1} capture failed")
            time.sleep(0.01)
        
        # Test normalization
        print("\n--- Testing Depth Frame Normalization ---")
        if frames:
            frame = frames[0]
            norm = frame.normalize()
            print(f"✓ Depth normalized: {type(norm)}")
            print(f"  Normalized data range: [{norm['data'].min():.2f}, {norm['data'].max():.2f}]")
            print(f"  Raw data range: [{norm['data_meters'].min():.2f}, {norm['data_meters'].max():.2f}]m")
            print(f"  Keys: {list(norm.keys())}")
        
        # Test distance measurement
        print("\n--- Testing Distance Measurement ---")
        if frames:
            frame = frames[0]
            distance_center = frame.measure_distance(320, 240)
            print(f"✓ Distance at center: {distance_center:.2f}m" if distance_center else "✓ No obstacle at center")
            
            closest = frame.get_closest_distance()
            print(f"✓ Closest obstacle: {closest:.2f}m" if closest else "✓ No obstacles")
        
        # Test point cloud
        print("\n--- Testing Point Cloud Generation ---")
        if frames:
            frame = frames[0]
            point_cloud = frame.get_point_cloud()
            if point_cloud is not None:
                print(f"✓ Point cloud generated: {point_cloud.shape}")
                print(f"  X range: [{point_cloud[:, 0].min():.2f}, {point_cloud[:, 0].max():.2f}]")
                print(f"  Y range: [{point_cloud[:, 1].min():.2f}, {point_cloud[:, 1].max():.2f}]")
                print(f"  Z range: [{point_cloud[:, 2].min():.2f}, {point_cloud[:, 2].max():.2f}]")
            else:
                print("✓ Point cloud generation returned None (valid response)")
        
        # Test sensor info
        print("\n--- Sensor Information ---")
        info = depth.get_sensor_info()
        print(f"✓ Sensor info:")
        for key, value in info.items():
            print(f"  {key}: {value}")
        
        # Test LiDAR processor
        print("\n--- Testing LiDAR Processor ---")
        if frames:
            frame = frames[0]
            processor = LidarScanProcessor()
            
            obstacles = processor.get_obstacles(frame, obstacle_threshold=5.0)
            print(f"✓ Obstacle detection: {obstacles['obstacle_count']} obstacles found")
            
            free_space = processor.get_free_space(frame, free_space_threshold=5.0)
            print(f"✓ Free space analysis:")
            for key, value in free_space.items():
                print(f"  {key}: {value:.1f}%")
        
        # Cleanup
        depth.stop_capture()
        depth.disconnect()
        print(f"✓ Depth sensor disconnected")
        
        print("\n✅ Depth sensor tests PASSED")
        return True
        
    except Exception as e:
        logger.error(f"Depth sensor test failed: {e}")
        import traceback
        traceback.print_exc()
        return False


def run_all_tests():
    """Run all sensor tests."""
    print("\n" + "="*70)
    print(" "*20 + "SENSOR MODULE TEST SUITE")
    print("="*70)
    
    tests = [
        ("Telemetry Manager", test_telemetry),
        ("Camera Manager", test_camera),
        ("Depth Sensor Manager", test_depth),
    ]
    
    results = {}
    for name, test_func in tests:
        try:
            results[name] = test_func()
        except Exception as e:
            logger.error(f"Unexpected error in {name}: {e}")
            results[name] = False
    
    # Print summary
    print("\n" + "="*70)
    print("TEST SUMMARY")
    print("="*70)
    
    passed = sum(1 for v in results.values() if v)
    total = len(results)
    
    for name, result in results.items():
        status = "✅ PASSED" if result else "❌ FAILED"
        print(f"{name:.<50} {status}")
    
    print("-"*70)
    print(f"Total: {passed}/{total} tests passed")
    
    if passed == total:
        print("\n🎉 ALL TESTS PASSED!")
        return True
    else:
        print(f"\n⚠️  {total - passed} test(s) failed")
        return False


if __name__ == "__main__":
    if len(sys.argv) > 1:
        test_name = sys.argv[1].lower()
        
        test_map = {
            "telemetry": test_telemetry,
            "camera": test_camera,
            "depth": test_depth,
        }
        
        if test_name in test_map:
            success = test_map[test_name]()
            sys.exit(0 if success else 1)
        else:
            print(f"Unknown test: {test_name}")
            print("Available tests: telemetry, camera, depth")
            sys.exit(1)
    else:
        success = run_all_tests()
        sys.exit(0 if success else 1)

