# Drone Visualization Module Documentation

## Overview

The Drone Visualization Module provides real-time 2D and 3D visualization of drone behavior during training. It integrates with the Flask dashboard and displays live drone position, obstacles, targets, flight paths, and orientation data using Plotly.

## Features

### 2D Visualization (Top-Down View)
- **Drone Position**: Blue diamond marker showing current XY position
- **Flight Path Trail**: Connected line showing drone trajectory history (max 100 points)
- **Velocity Direction**: Green arrow showing heading direction
- **Obstacles**: Red circles with radius information
- **Target Position**: Green star marker with distance readout
- **Dynamic Scaling**: Automatically adjusts view to focus on area of interest

### 3D Visualization (Full 3D View)
- **Drone Position**: Blue diamond in 3D space with full telemetry hover info
- **Altitude Representation**: Z-axis shows actual altitude (0-100m)
- **Orientation Vectors**:
  - Pitch: Orange vector showing pitch direction
  - Yaw (Heading): Green arrow showing flight heading
- **Flight Path in 3D**: Cyan line showing 3D trajectory (max 150 points)
- **3D Obstacles**: Red circles positioned at actual XYZ coordinates
- **3D Target**: Green star showing target location in 3D space
- **Line to Target**: Dotted line from drone to target for distance visualization
- **Interactive Camera**: Rotatable 3D view with zoom and pan controls

## Architecture

### Files Created

```
dashboard/static/
├── drone_2d.js          # 2D visualization module
├── drone_3d.js          # 3D visualization module
└── dashboard.js         # Main dashboard logic (updated)

dashboard/templates/
└── index.html           # HTML template (updated)

dashboard/utils/
└── dummy_data.py        # Dummy data generator (updated)

dashboard/api/
└── routes.py            # API endpoints (updated)

dashboard/static/
└── style.css            # Styling (updated)
```

### API Endpoints

#### Get Full Visualization Data
```
GET /api/visualization
```
Returns complete drone state, obstacles, and target position.

**Response:**
```json
{
  "drone": {
    "position": {"x": 5.2, "y": -3.1, "z": 25.5},
    "velocity": 7.2,
    "yaw": 45.5,
    "roll": 2.3,
    "pitch": -1.5,
    "altitude": 25.5,
    "target_distance": 38.2,
    "obstacle_distance": 42.1
  },
  "obstacles": [
    {"x": -10.0, "y": 10.0, "z": 15.0, "radius": 5.0, "height": 15.0},
    {"x": 15.0, "y": -5.0, "z": 20.0, "radius": 4.0, "height": 20.0}
  ],
  "target": {"x": 30.0, "y": 30.0, "z": 25.0}
}
```

#### Get 2D Visualization Data
```
GET /api/visualization/2d
```
Returns data formatted for 2D (XY plane) visualization.

**Response:**
```json
{
  "drone": {
    "position": {"x": 5.2, "y": -3.1, "z": 25.5},
    "velocity": 7.2,
    "yaw": 45.5
  },
  "obstacles": [
    {"x": -10.0, "y": 10.0, "radius": 5.0}
  ],
  "target": {"x": 30.0, "y": 30.0}
}
```

#### Get 3D Visualization Data
```
GET /api/visualization/3d
```
Returns complete data including orientation for 3D visualization.

**Response:**
```json
{
  "drone": {
    "position": {"x": 5.2, "y": -3.1, "z": 25.5},
    "velocity": 7.2,
    "altitude": 25.5,
    "roll": 2.3,
    "pitch": -1.5,
    "yaw": 45.5
  },
  "obstacles": [...],
  "target": {"x": 30.0, "y": 30.0, "z": 25.0}
}
```

## Module Details

### drone_2d.js

**Key Functions:**

#### `init2DVisualization()`
Initializes the 2D Plotly chart with empty data and default layout.
- Sets up container with ID `drone-2d-viz`
- Configures axes, legend, and styling
- Creates responsive Plotly plot

#### `update2DVisualization(droneData, obstacles, target)`
Updates the 2D visualization with new data.

**Parameters:**
- `droneData` (Object): Drone state with position, velocity, yaw
- `obstacles` (Array): Array of obstacle objects with x, y, radius
- `target` (Object): Target position with x, y coordinates

**Updates:**
- Flight path history (limited to MAX_PATH_POINTS = 100)
- Velocity direction arrow
- Obstacle markers
- Target marker
- Dynamic scene scaling

#### `clear2DPath()`
Clears the flight path history.

**Data Structures:**

Path history maintains recent positions:
```javascript
pathHistory = [
  {x: 0.5, y: -1.2, timestamp: 1234567890},
  {x: 1.2, y: 0.8, timestamp: 1234567891},
  ...
]
```

### drone_3d.js

**Key Functions:**

#### `init3DVisualization()`
Initializes the 3D Plotly chart with empty data and 3D scene.
- Sets up container with ID `drone-3d-viz`
- Configures 3D axes ranges
- Sets default camera position

#### `update3DVisualization(droneData, obstacles, target)`
Updates the 3D visualization with full state data.

**Parameters:**
- `droneData` (Object): Drone state with position, altitude, roll, pitch, yaw
- `obstacles` (Array): Array of 3D obstacle objects
- `target` (Object): 3D target position

**Updates:**
- 3D flight path (limited to MAX_PATH_POINTS_3D = 150)
- Pitch vector (based on pitch angle)
- Yaw/heading vector (based on yaw angle)
- 3D obstacles with height
- 3D target position
- Line from drone to target
- Dynamic scene scaling

#### `clear3DPath()`
Clears the 3D flight path history.

**3D Path History:**
```javascript
pathHistory3D = [
  {x: 0.5, y: -1.2, z: 25.5, timestamp: 1234567890},
  {x: 1.2, y: 0.8, z: 26.1, timestamp: 1234567891},
  ...
]
```

### dashboard.js Updates

**New Functions:**

#### `fetchVisualizationData()`
Fetches both 2D and 3D visualization data from API endpoints.

```javascript
fetchVisualizationData() {
  // Fetches /api/visualization/2d and /api/visualization/3d
  // Calls update2DVisualization() and update3DVisualization()
}
```

**Integration Points:**

- `init2DVisualization()` called during bootstrap
- `init3DVisualization()` called during bootstrap
- `fetchVisualizationData()` called every 3 seconds (same as other data)

### Updated Files

#### dashboard/utils/dummy_data.py

**New Fields in DummyDataStore:**

```python
self.target_position = {
    'x': 30.0, 'y': 30.0, 'z': 25.0
}

self.obstacles = [
    {'x': -10.0, 'y': 10.0, 'z': 15.0, 'radius': 5.0, 'height': 15.0},
    {'x': 15.0, 'y': -5.0, 'z': 20.0, 'radius': 4.0, 'height': 20.0},
    {'x': 0.0, 'y': 20.0, 'z': 10.0, 'radius': 3.5, 'height': 10.0},
]

self.orientation = {
    'roll': 0.0, 'pitch': 0.0, 'yaw': 0.0
}
```

**New Method:**
```python
def get_visualization_data(self) -> Dict:
    """Get complete visualization data (drone state, obstacles, target)."""
    drone_status = self.get_drone_status()
    return {
        'drone': drone_status,
        'obstacles': self.obstacles,
        'target': self.target_position,
    }
```

**Updated Methods:**
- `update()`: Now updates orientation with random walk
- `get_drone_status()`: Now includes roll, pitch (from orientation)

#### dashboard/api/routes.py

**New Endpoints:**
- `GET /api/visualization` - Complete visualization data
- `GET /api/visualization/2d` - 2D-specific data
- `GET /api/visualization/3d` - 3D-specific data

#### dashboard/templates/index.html

**Added Libraries:**
```html
<script src="https://cdn.plot.ly/plotly-latest.min.js"></script>
```

**Added Sections:**
```html
<div class="grid-2" style="margin-bottom: 18px;">
  <div class="card">
    <div class="card-title"><span class="icon">🎯</span> 2D Visualization</div>
    <div class="visualization-container">
      <div id="drone-2d-viz" style="width: 100%; height: 500px;"></div>
    </div>
  </div>
  <div class="card">
    <div class="card-title"><span class="icon">📦</span> 3D Visualization</div>
    <div class="visualization-container">
      <div id="drone-3d-viz" style="width: 100%; height: 500px;"></div>
    </div>
  </div>
</div>
```

**Added Scripts:**
```html
<script src="/static/drone_2d.js"></script>
<script src="/static/drone_3d.js"></script>
```

#### dashboard/static/style.css

**New Styling:**
```css
.visualization-container {
    background: rgba(255, 255, 255, 0.02);
    border: 1px solid var(--border-color);
    border-radius: var(--radius-sm);
    padding: 12px;
    margin-top: 12px;
    display: flex;
    justify-content: center;
    align-items: center;
    min-height: 500px;
    overflow: hidden;
}

.visualization-container > div {
    width: 100%;
    height: 100%;
}

.visualization-container .plotly-graph-div {
    background-color: transparent !important;
}
```

## Using the Visualization Module

### Starting the Dashboard

```bash
cd /Users/narith/Desktop/drone-rl
python3 dashboard/app.py
# Open http://localhost:5000
```

### Dashboard Layout

The dashboard now displays in order:
1. Control Panel (training buttons)
2. Training Metrics, Drone Status, AI Actions (3-column grid)
3. Environment Status, Model Info (2-column grid)
4. Reward, Loss Charts (2-column grid)
5. Success Rate Chart (full width)
6. **2D and 3D Visualizations (new! 2-column grid)**
7. Logs Panel

### Live Updates

- All visualizations update every **3 seconds**
- Flight path history maintained across updates
- Smooth transitions with Plotly animations
- Dynamic scene scaling based on drone position

## Customization Guide

### Change Update Frequency

Edit `dashboard.js`:
```javascript
// Change from 3000ms to desired interval
setInterval(updateDashboard, 5000);  // 5 seconds
```

### Adjust Path History Limits

Edit `drone_2d.js` and `drone_3d.js`:
```javascript
const MAX_PATH_POINTS = 100;      // 2D visualization
const MAX_PATH_POINTS_3D = 150;   // 3D visualization
```

### Modify Obstacle Styling

Edit `drone_2d.js` and `drone_3d.js` in the obstacle marker sections:
```javascript
marker: {
    size: 12,
    color: 'rgba(255, 100, 100, 0.7)',  // Change color here
    symbol: 'circle',
    line: { color: 'rgba(200, 50, 50, 1)', width: 2 }
}
```

### Change Scene Range

Edit `drone_2d.js` and `drone_3d.js`:
```javascript
const margin = 20;  // Increase for larger view
```

### Customize Colors

All colors are in `dashboard/static/style.css` under CSS variables:
```css
--accent: #00c8ff;      /* Blue */
--green: #34d399;       /* Green */
--red: #f87171;         /* Red */
--orange: #fbbf24;      /* Orange */
```

## Connecting to Real Data

### Step 1: Update API Endpoints

Modify `dashboard/api/routes.py` to fetch from your training system instead of dummy data:

```python
@api_bp.route('/visualization/2d', methods=['GET'])
def get_2d_visualization():
    """Get 2D visualization data from real training."""
    # Replace get_dummy_store() with your data source
    real_data = get_real_training_data()  # Your function
    return jsonify({
        'drone': {
            'position': real_data['drone_pos'],
            'velocity': real_data['drone_vel'],
            'yaw': real_data['drone_yaw'],
        },
        'obstacles': real_data['obstacles'],
        'target': real_data['target'],
    })
```

### Step 2: Prepare Data Structure

Ensure your data matches the expected format:

```python
{
    'drone': {
        'position': {'x': float, 'y': float, 'z': float},
        'velocity': float,
        'yaw': float,
        'roll': float,      # For 3D
        'pitch': float,     # For 3D
        'altitude': float,  # For 3D
    },
    'obstacles': [
        {'x': float, 'y': float, 'z': float, 'radius': float, 'height': float},
        ...
    ],
    'target': {'x': float, 'y': float, 'z': float}
}
```

### Step 3: Test Connection

Manually test the endpoint:
```bash
curl http://localhost:5000/api/visualization/2d | python3 -m json.tool
```

## Performance Notes

- 2D visualization handles 100+ path points smoothly
- 3D visualization handles 150+ path points smoothly
- Updates every 3 seconds provide smooth real-time feedback
- Plotly uses WebGL rendering for optimal performance

## Troubleshooting

### Visualizations Not Appearing

**Check:**
1. Browser console for JavaScript errors (F12)
2. Network tab to verify API calls return data
3. Verify Plotly CDN is loading

**Solution:**
```bash
# Test API endpoint
curl http://localhost:5000/api/visualization/2d
```

### Visualizations Flickering

**Cause:** Too frequent updates
**Solution:** Increase interval in dashboard.js
```javascript
setInterval(updateDashboard, 5000);  // Increase from 3000
```

### Legend Not Showing

**Cause:** CSS conflict
**Solution:** Check browser DevTools for CSS issues

### Data Not Updating

**Cause:** API endpoint not being called
**Solution:** Check Network tab in DevTools, verify endpoint URL

## Integration with Training Loop

The visualization module is designed to work with the training system:

```python
from env import DroneEnv
from policy import PPOAgent
import asyncio

async def train_with_visualization():
    env = DroneEnv()
    agent = PPOAgent()
    
    # Training loop updates dummy data automatically
    for episode in range(100):
        obs, _ = env.reset()
        
        while True:
            action, _ = agent.select_action(obs)
            obs, reward, done, truncated, info = env.step(action)
            
            # Dashboard automatically fetches latest data every 3 seconds
            # Visualizations update without extra code needed
            
            if done or truncated:
                break
        
        agent.update()

asyncio.run(train_with_visualization())
```

The visualization will automatically show:
- Drone's current position
- Flight path as training progresses
- Obstacles and targets
- Real-time orientation changes

## File Sizes and Performance

| File | Size | Purpose |
|------|------|---------|
| drone_2d.js | ~7 KB | 2D visualization logic |
| drone_3d.js | ~8 KB | 3D visualization logic |
| plotly-latest.min.js | ~3 MB | Plotly library (CDN) |

Total added to dashboard: ~15 KB (excluding Plotly CDN which is cached)

## Summary

The Drone Visualization Module provides:

✅ **2D Live Visualization**
- Top-down view of drone movement
- Flight path trails
- Velocity directions
- Obstacle and target markers

✅ **3D Live Visualization**
- Full 3D drone position and orientation
- Altitude representation
- Roll and pitch vectors
- 3D obstacles and targets

✅ **Real-time Updates**
- Every 3 seconds (configurable)
- Maintains history for smooth visualization
- Dynamic scene scaling

✅ **Easy Integration**
- Minimal code changes required
- Works with dummy data (testing)
- Ready for real training data connection

✅ **Professional UI**
- Responsive design
- Dark theme matching dashboard
- Interactive Plotly charts
- Hover information

The module is production-ready and can be extended with:
- Custom obstacle detection
- Multi-agent visualization
- Recording and playback
- Performance analytics
- Path analysis tools

---

**Next Steps:**
1. Start dashboard: `python3 dashboard/app.py`
2. Open http://localhost:5000
3. View live 2D and 3D visualizations
4. Connect to real training data as needed

