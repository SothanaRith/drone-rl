"""
Dashboard Module README
=======================
Complete web-based monitoring dashboard for drone RL training.
"""

# Dashboard Module Documentation

## Overview

The dashboard module provides a comprehensive web-based interface for monitoring
autonomous drone reinforcement learning training in real-time.

## Features

### 1. Training Monitoring
- Current episode tracking
- Real-time reward display
- Average reward calculation
- Loss visualization
- Success rate monitoring
- Collision tracking
- Learning rate display
- Total steps counter
- Elapsed training time

### 2. Drone Live Status
- 3D Position (X, Y, Z)
- Velocity components (Vx, Vy, Vz)
- Attitude angles (Roll, Pitch, Yaw)
- Altitude monitoring
- Target distance tracking
- Obstacle avoidance distance
- Battery percentage

### 3. AI Action Output
- Velocity command X (Vx)
- Velocity command Y (Vy)
- Velocity command Z (Vz)
- Yaw rate command
- Real-time action visualization

### 4. Environment Status
- Simulator connection status
- MAVSDK connection status
- Sensor health monitoring (IMU, GPS, Barometer, Battery)
- Policy loading status
- Connection indicators with live updates

### 5. Live Charts
- **Reward Curve**: Episode-by-episode reward tracking
- **Loss Curve**: Training loss progression
- **Success Rate Trend**: Success percentage over time
- Auto-updating with latest 30 episodes
- Interactive Chart.js visualization

### 6. Logs Panel
- Latest training logs
- Latest control logs
- Latest sensor logs
- Color-coded by log type
- Auto-scrolling display

### 7. Control Buttons
- **Start Training**: Begin training episode
- **Pause Training**: Pause ongoing training
- **Resume Training**: Resume paused training
- **Stop Training**: Terminate training session
- **Save Model**: Save current checkpoint
- **Load Model**: Load previous checkpoint

### 8. Model Information
- Current checkpoint name
- Last save timestamp
- Model file path
- Auto-updating timestamps ("Just now", "2m ago", etc.)

## File Structure

```
dashboard/
├── __init__.py              # Package initialization
├── app.py                   # Flask application
├── api/
│   ├── __init__.py          # API routes (uses Blueprint)
│   └── routes.py            # (empty - routes defined in __init__.py)
├── templates/
│   └── index.html           # Dashboard UI template
├── static/
│   └── dashboard.js         # Frontend logic and chart management
└── utils/
    ├── __init__.py
    └── dummy_data.py        # Dummy data generator for testing
```

## API Endpoints

### Data Endpoints

- `GET /api/training` - Training metrics
- `GET /api/drone` - Drone status
- `GET /api/action` - AI action output
- `GET /api/environment` - Environment status
- `GET /api/logs` - Latest logs
- `GET /api/status` - Full system status

### Chart Data Endpoints

- `GET /api/chart-data/rewards` - Reward history
- `GET /api/chart-data/losses` - Loss history
- `GET /api/chart-data/success-rate` - Success rate history

### Control Endpoints

- `POST /api/control/start` - Start training
- `POST /api/control/pause` - Pause training
- `POST /api/control/resume` - Resume training
- `POST /api/control/stop` - Stop training
- `POST /api/control/save` - Save model
- `POST /api/control/load` - Load model

## Running the Dashboard

### Prerequisites

```bash
pip install flask
```

### Start the Dashboard Server

```bash
python dashboard/app.py
```

Output:
```
============================================================
DRONE RL DASHBOARD
============================================================

Starting Flask server...
→ Open http://localhost:5000

API Endpoints:
  GET  /api/training       - Training metrics
  GET  /api/drone          - Drone status
  GET  /api/action         - AI action output
  GET  /api/environment    - Environment status
  GET  /api/logs           - Latest logs
  GET  /api/status         - Full system status
  POST /api/control/*      - Training control
============================================================
```

### Access the Dashboard

Open your browser and navigate to:
```
http://localhost:5000
```

## Dummy Data System

The dashboard currently uses the `DummyDataStore` for testing purposes.

### Features

- Generates realistic training progression
- Simulates drone movement patterns
- Creates plausible sensor readings
- Updates every 3 seconds on the dashboard
- Maintains history of last 50 episodes for charts

### How to Test

1. Run the dashboard server
2. Observe the auto-updating metrics
3. Data progresses realistically
4. Click control buttons to see API responses

### Integration with Real Training

To integrate with actual training:

1. Replace `DummyDataStore` with actual training state
2. Update `get_dummy_store()` function to return training state
3. Ensure the following data flows to the API:
   - Training metrics from `trainer.py`
   - Drone telemetry from `sensors/`
   - Agent action from `policy/`
   - System status from simulators

## Dashboard Features in Detail

### Auto-Refresh

Dashboard updates every 3 seconds:
- Fetches latest data from all API endpoints
- Updates metrics displays
- Refreshes charts (non-blocking)
- Updates log panel

### Responsive Design

- Desktop: 3-column layout for main metrics
- Tablet: 2-column layout
- Mobile: Single column layout

### Color-Coded Indicators

- **Green**: Optimal values, connected systems
- **Orange**: Warning values, degraded performance
- **Red**: Critical values, disconnected systems
- **Cyan**: Information and action buttons

### Chart Visualization

Uses Chart.js with:
- Smooth line interpolation
- Real-time updates
- Color-coded datasets
- Responsive sizing
- Automatic axis scaling

## Customization

### Styling

Edit `/dashboard/static/index.html` to:
- Change color scheme
- Adjust layout
- Add/remove sections
- Modify fonts and sizes

### API Responses

Edit `/dashboard/api/__init__.py` to:
- Add new endpoints
- Modify data structure
- Add computed fields

### Update Frequency

In `/dashboard/static/dashboard.js`:
```javascript
// Change refresh interval (currently 3000ms = 3 seconds)
setInterval(updateDashboard, 3000);  // Modify this value
```

## Performance Considerations

- Charts keep only last 30 episodes to prevent memory bloat
- Logs display limit: 5 entries
- Non-blocking chart updates (no animation during refresh)
- Efficient data fetching with Promise.all()

## Future Enhancements

- [ ] Real database backend
- [ ] Training pause/resume functionality
- [ ] Checkpoint management interface
- [ ] Model weight visualization
- [ ] Policy gradient analysis
- [ ] Reward prediction
- [ ] Multi-agent monitoring
- [ ] Export data to CSV/JSON
- [ ] Dark/Light theme toggle
- [ ] Real-time terminal output

## Testing

Run the dashboard test:

```bash
python test_dashboard.py
```

This verifies:
- Flask app creation
- All API endpoints
- Dummy data generation
- Data update mechanics

## Troubleshooting

### Dashboard not updating

1. Check console for JavaScript errors
2. Verify API endpoints are responding: `curl http://localhost:5000/api/training`
3. Check Flask server logs for errors
4. Ensure all API endpoints are properly registered

### Missing CSS/JS files

1. Verify `dashboard/static/` directory exists
2. Verify `dashboard/static/dashboard.js` exists
3. Check Flask static folder configuration in `app.py`

### Port already in use

1. Flask defaults to port 5000
2. To use different port, modify `app.py`:
   ```python
   app.run(debug=True, host='localhost', port=YOUR_PORT)
   ```

## Summary

The dashboard is a complete, modular monitoring solution for the drone RL project.
It currently uses dummy data for testing but is ready to be integrated with the
actual training pipeline once the training module is operational.

All components are isolated and can be updated independently without affecting
other parts of the system.
