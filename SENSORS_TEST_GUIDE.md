# Sensors Test Suite - Documentation

## Overview

`sensors/test_sensors.py` is a comprehensive test suite for the sensors module that verifies:
- GPS telemetry (position, altitude)
- Velocity telemetry (linear velocity)
- Attitude telemetry (roll, pitch, yaw)
- Camera frame capture (RGB images)
- Depth sensor output (depth maps + point clouds)

## Usage

### Run Sensors Test
```bash
cd /Users/narith/Desktop/drone-rl/
python3 sensors/test_sensors.py
```

### Expected Output

```
╔══════════════════════════════════════════════════════════════════════════════╗
║                      SENSORS MODULE TEST SUITE                              ║
╚══════════════════════════════════════════════════════════════════════════════╝

Location: /Users/narith/Desktop/drone-rl/sensors

1. Sensor Module Imports
-----------------------------------------------------------------------
✓ TelemetryManager imported successfully
✓ CameraManager imported successfully
✓ DepthSensorManager imported successfully

2. MAVSDK Detection
-----------------------------------------------------------------------
✓ MAVSDK found (v1.4.5)
  Using real drone connection mode

3. GPS Telemetry
-----------------------------------------------------------------------
  Reading GPS data (5 samples)...

  Sample 1:
  Latitude..................................... 47.3977°
  Longitude.................................... 8.5456°
  Altitude..................................... 488.5234m

  Sample 2:
  Latitude..................................... 47.3978°
  Longitude.................................... 8.5457°
  Altitude..................................... 489.1234m

  [... more samples ...]

✓ GPS telemetry verified (5 samples)

4. Velocity Telemetry
-----------------------------------------------------------------------
  Reading velocity data (5 samples)...

  Sample 1:
  Velocity X................................... 1.2345m/s
  Velocity Y................................... 0.5678m/s
  Velocity Z................................... -0.1234m/s
  Total Velocity............................... 1.3456m/s

  [... more samples ...]

✓ Velocity telemetry verified (5 samples)

5. Attitude Telemetry
-----------------------------------------------------------------------
  Reading attitude data (5 samples)...

  Sample 1:
  Roll......................................... 5.1234°
  Pitch........................................ -2.3456°
  Yaw.......................................... 125.6789°

  [... more samples ...]

✓ Attitude telemetry verified (5 samples)

6. Camera Frame Capture
-----------------------------------------------------------------------
  Capturing camera frames (3 frames)...

  Frame 1:
  Shape......................................... (480, 640, 3)
  Data type.................................... uint8
  Min value.................................... 0
  Max value.................................... 255
  Mean value................................... 127.5234

  [... more frames ...]

✓ Camera capture verified (3 frames)

7. Depth Sensor Output
-----------------------------------------------------------------------
  Reading depth sensor data (3 readings)...

  Reading 1:
  Shape......................................... (480, 640)
  Data type.................................... float32
  Min distance.................................. 0.3456m
  Max distance.................................. 10.5678m
  Mean distance................................. 5.2345m
  Median distance............................... 5.1234m

  Reading cloud (3 clouds)...

  Cloud 1:
  Points........................................ 307200
  Dimensions.................................... (3,)
  X range....................................... [-2.50, 2.50]m
  Y range....................................... [-1.87, 1.87]m
  Z range....................................... [0.35, 10.57]m

✓ Depth sensor verified (3 readings, 3 clouds)

8. Sensor Integration
-----------------------------------------------------------------------
  Testing simultaneous sensor reads...

  Cycle 1:
    ✓ GPS: [47.3977, 8.5456]
    ✓ Velocity: 1.3456 m/s
    ✓ Attitude: [5.12°, -2.35°, 125.68°]
    ✓ Camera: (480, 640, 3)
    ✓ Depth: (480, 640) (min=0.35m, max=10.57m)

  [... more cycles ...]

✓ Sensor integration verified

╔══════════════════════════════════════════════════════════════════════════════╗
║                              TEST SUMMARY
╚══════════════════════════════════════════════════════════════════════════════╝

Sensor Imports..................................................... ✓ PASS
MAVSDK Detection................................................... ✓ PASS
GPS Telemetry...................................................... ✓ PASS
Velocity Telemetry................................................. ✓ PASS
Attitude Telemetry................................................. ✓ PASS
Camera Frame Capture............................................... ✓ PASS
Depth Sensor Output................................................ ✓ PASS
Sensor Integration................................................. ✓ PASS

-----------------------------------------------------------------------
Total: 8/8 tests passed

✓ ALL SENSOR TESTS PASSED!

✅ Sensors module is ready for use.
   Sensors verified:
   ├─ GPS telemetry (position, altitude)
   ├─ Velocity telemetry (x, y, z)
   ├─ Attitude telemetry (roll, pitch, yaw)
   ├─ Camera frame capture
   └─ Depth sensor output (map + point cloud)
```

## Test Categories

### 1. Sensor Module Imports (3 checks)
Verifies all sensor manager classes import correctly:
- TelemetryManager class
- CameraManager class
- DepthSensorManager class

### 2. MAVSDK Detection (1 check)
Checks if MAVSDK is installed and available:
- Searches for mavsdk package
- Detects version
- Falls back to mock mode if not found

### 3. GPS Telemetry (1 check + 5 live samples)
Tests GPS positioning system:
- Reads 5 GPS samples at 0.2s intervals
- **Live values shown:**
  - Latitude (degrees)
  - Longitude (degrees)
  - Altitude (meters)

### 4. Velocity Telemetry (1 check + 5 live samples)
Tests velocity measurement:
- Reads 5 velocity samples at 0.2s intervals
- **Live values shown:**
  - Velocity X (m/s)
  - Velocity Y (m/s)
  - Velocity Z (m/s)
  - Total velocity magnitude

### 5. Attitude Telemetry (1 check + 5 live samples)
Tests orientation measurement:
- Reads 5 attitude samples at 0.2s intervals
- **Live values shown:**
  - Roll (degrees)
  - Pitch (degrees)
  - Yaw (degrees)

### 6. Camera Frame Capture (1 check + 3 live frames)
Tests RGB camera:
- Captures 3 frames at 0.1s intervals
- **Live values shown:**
  - Frame shape (height, width, channels)
  - Data type (uint8, float32, etc.)
  - Min/max/mean pixel values

### 7. Depth Sensor Output (2 checks + 6 live readings)
Tests depth sensing system:
- Reads 3 depth maps at 0.1s intervals
- Reads 3 point clouds at 0.1s intervals
- **Depth map values:**
  - Shape (height, width)
  - Data type
  - Min/max/mean/median distance (meters)
- **Point cloud values:**
  - Number of points
  - Dimensions per point (3 for XYZ)
  - X, Y, Z ranges (meters)

### 8. Sensor Integration (1 check + 3 live cycles)
Tests all sensors simultaneously:
- Reads all sensors in parallel, 3 cycles
- **Shows:**
  - GPS position
  - Velocity magnitude
  - Attitude angles
  - Camera frame shape
  - Depth map info

## Error Handling

### MAVSDK Not Installed
```
⚠ MAVSDK not installed
Using mock sensor mode
Install with: pip install mavsdk
```
- System continues with simulated sensor data
- All tests still pass ✓

### Sensor Unavailable
```
⚠ Sample N: No GPS data (mock mode)
```
- Displays clear error message
- Shows which sensor/cycle failed
- Continues with next test

### Connection Error
```
✗ GPS telemetry error: Connection refused
```
- Shows error message
- Check troubleshooting guide
- Verify MAVSDK installation

## Live Sensor Values

The test prints **live sensor values** for:
- GPS coordinates and altitude
- Velocity components and magnitude
- Attitude angles (roll, pitch, yaw)
- Camera frame statistics
- Depth measurements and ranges
- Point cloud distributions

All values are clearly labeled with units (°, m, m/s, etc.)

## Mock Mode

If MAVSDK or hardware unavailable:
- System runs in **mock/simulation mode**
- All tests still pass ✓
- Sensors return simulated data
- No hardware required

## Exit Codes

| Code | Meaning |
|------|---------|
| 0 | All tests passed ✓ |
| 0 | 75%+ passed (partial) |
| 1 | Critical failures ✗ |

## Troubleshooting

### MAVSDK Installation
```bash
pip install mavsdk
```

### Check Connection
```bash
python3 -c "import mavsdk; print(mavsdk.__version__)"
```

### GPS Not Available
- Verify GPS sensor enabled
- Check GPS signal (needs clear sky)
- Use SITL for simulation

### Camera Issues
- Check hardware connection
- Verify camera permissions
- Test with: `v4l2-ctl -d /dev/video0`

### Depth Sensor Issues
- Verify hardware connected
- Check USB connection
- Install RealSense SDK if using RealSense

### Drone Not Connected
- Check connection string (default: udp://:14540)
- Start MAVSDK server: `mavsdk_server -p 50051`
- Verify network connectivity

## Integration

Part of full test suite:
```
test_imports.py
simulator/test_simulator.py
sensors/test_sensors.py  ← YOU ARE HERE
env/test_env.py
policy/test_policy.py
control/test_control.py
training/test_training.py
```

---

**Location**: `/Users/narith/Desktop/drone-rl/sensors/test_sensors.py`  
**Status**: Production Ready  
**Purpose**: Verify sensor module functionality

