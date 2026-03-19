#!/usr/bin/env python3
"""
Drone RL Dashboard
==================
Web dashboard for monitoring autonomous drone RL training and system status.

Features:
    - Real-time training metrics
    - Live drone status monitoring
    - AI action visualization
    - System connectivity status
    - Training control buttons
    - Live charts (reward, loss, success rate)
    - Training logs panel

Usage:
    python dashboard/app.py

Then open: http://localhost:5000
"""

import sys
from pathlib import Path

# Add workspace to path
sys.path.insert(0, str(Path(__file__).parent.parent))

from flask import Flask, render_template
from dashboard.api import init_app as init_api

# Create Flask app
app = Flask(__name__, 
            template_folder='templates',
            static_folder='static',
            static_url_path='/static')


def create_app():
    """Create and configure Flask app."""
    
    # Initialize API
    init_api(app)
    
    @app.route('/')
    def index():
        """Main dashboard page."""
        return render_template('index.html')
    
    @app.route('/health')
    def health():
        """Health check endpoint."""
        return {'status': 'ok'}
    
    return app


if __name__ == '__main__':
    app = create_app()
    print("\n" + "="*60)
    print("DRONE RL DASHBOARD")
    print("="*60)
    print("\nStarting Flask server...")
    print("→ Open http://localhost:5050")
    print("\nAPI Endpoints:")
    print("  GET  /api/training       - Training metrics")
    print("  GET  /api/drone          - Drone status")
    print("  GET  /api/action         - AI action output")
    print("  GET  /api/environment    - Environment status")
    print("  GET  /api/logs           - Latest logs")
    print("  GET  /api/status         - Full system status")
    print("  POST /api/control/*      - Training control")
    print("="*60 + "\n")
    
    app.run(debug=True, host='localhost', port=5050)
