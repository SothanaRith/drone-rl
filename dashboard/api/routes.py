"""
Dashboard API Routes
====================
All API endpoints for dashboard data updates.
Organized by: data endpoints, chart endpoints, control endpoints.
"""

from flask import Blueprint, jsonify, request
from dashboard.utils.dummy_data import get_dummy_store

api_bp = Blueprint('api', __name__, url_prefix='/api')


# ─── Data Endpoints ─────────────────────────────────────────────────────────────

@api_bp.route('/training', methods=['GET'])
def get_training_metrics():
    """Get current training metrics."""
    store = get_dummy_store()
    store.update()
    return jsonify(store.get_training_metrics())


@api_bp.route('/drone', methods=['GET'])
def get_drone_status():
    """Get live drone telemetry."""
    store = get_dummy_store()
    return jsonify(store.get_drone_status())


@api_bp.route('/action', methods=['GET'])
def get_action():
    """Get AI action output (velocity commands)."""
    store = get_dummy_store()
    return jsonify(store.get_action_output())


@api_bp.route('/environment', methods=['GET'])
def get_environment():
    """Get environment & sensor connectivity status."""
    store = get_dummy_store()
    return jsonify(store.get_environment_status())


@api_bp.route('/logs', methods=['GET'])
def get_logs():
    """Get latest training, control, and sensor logs."""
    store = get_dummy_store()
    return jsonify(store.get_logs())


@api_bp.route('/model', methods=['GET'])
def get_model_info():
    """Get model checkpoint information."""
    store = get_dummy_store()
    return jsonify(store.get_model_info())


@api_bp.route('/status', methods=['GET'])
def get_status():
    """Get full aggregate system status."""
    store = get_dummy_store()
    return jsonify({
        'training': store.get_training_metrics(),
        'drone': store.get_drone_status(),
        'action': store.get_action_output(),
        'environment': store.get_environment_status(),
        'model': store.get_model_info(),
    })


@api_bp.route('/training/intelligence', methods=['GET'])
def get_intelligence():
    """Get automated training intelligence decisions and health score."""
    store = get_dummy_store()
    return jsonify(store.get_intelligence_status())


# ─── Validation & Fake Learning Endpoints ─────────────────────────────────────

@api_bp.route('/validation', methods=['GET'])
def get_validation():
    """Get full validation status (metrics, warnings, reward breakdown, actions, replay)."""
    store = get_dummy_store()
    return jsonify(store.get_validation_status())


@api_bp.route('/validation/warnings', methods=['GET'])
def get_validation_warnings():
    """Get only fake learning warnings."""
    store = get_dummy_store()
    return jsonify(store.get_validation_status()['warnings'])


@api_bp.route('/validation/reward-breakdown', methods=['GET'])
def get_reward_breakdown():
    """Get reward component breakdown."""
    store = get_dummy_store()
    return jsonify(store.get_validation_status()['reward_breakdown'])


@api_bp.route('/validation/actions', methods=['GET'])
def get_validation_actions():
    """Get action distribution tracking data."""
    store = get_dummy_store()
    return jsonify(store.get_validation_status()['action_summary'])


# ─── Chart Data Endpoints ───────────────────────────────────────────────────────

@api_bp.route('/chart-data/rewards', methods=['GET'])
def get_reward_chart():
    """Get reward history for chart rendering."""
    store = get_dummy_store()
    return jsonify(store.rewards_history)


@api_bp.route('/chart-data/losses', methods=['GET'])
def get_loss_chart():
    """Get loss history for chart rendering."""
    store = get_dummy_store()
    return jsonify(store.losses_history)


@api_bp.route('/chart-data/success-rate', methods=['GET'])
def get_success_rate_chart():
    """Get success rate history for chart rendering."""
    store = get_dummy_store()
    return jsonify(store.success_rates_history)


# ─── Visualization Endpoints ────────────────────────────────────────────────────

@api_bp.route('/visualization', methods=['GET'])
def get_visualization_data():
    """Get complete visualization data (drone, obstacles, target)."""
    store = get_dummy_store()
    return jsonify(store.get_visualization_data())


@api_bp.route('/visualization/2d', methods=['GET'])
def get_2d_visualization():
    """Get 2D visualization data (top-down view)."""
    store = get_dummy_store()
    data = store.get_visualization_data()
    return jsonify({
        'drone': {
            'position': data['drone']['position'],
            'velocity': data['drone']['velocity'],
            'velocity_components': data['drone'].get('velocity_components', {}),
            'yaw': data['drone']['yaw'],
        },
        'obstacles': [
            {'x': obs['x'], 'y': obs['y'], 'radius': obs.get('radius', 5.0)}
            for obs in data['obstacles']
        ],
        'target': {'x': data['target']['x'], 'y': data['target']['y']},
        'flight_path': [
            {'x': p['x'], 'y': p['y']} for p in data.get('flight_path', [])
        ],
    })


@api_bp.route('/visualization/3d', methods=['GET'])
def get_3d_visualization():
    """Get 3D visualization data (full 3D view)."""
    store = get_dummy_store()
    data = store.get_visualization_data()
    return jsonify({
        'drone': {
            'position': data['drone']['position'],
            'velocity': data['drone']['velocity'],
            'velocity_components': data['drone'].get('velocity_components', {}),
            'altitude': data['drone']['altitude'],
            'roll': data['drone']['roll'],
            'pitch': data['drone']['pitch'],
            'yaw': data['drone']['yaw'],
        },
        'obstacles': data['obstacles'],
        'target': data['target'],
        'flight_path': data.get('flight_path', []),
    })


# ─── Control Endpoints ──────────────────────────────────────────────────────────

@api_bp.route('/control/start', methods=['POST'])
def start_training():
    """Start training."""
    return jsonify({'status': 'success', 'message': 'Training started'})


@api_bp.route('/control/pause', methods=['POST'])
def pause_training():
    """Pause training."""
    return jsonify({'status': 'success', 'message': 'Training paused'})


@api_bp.route('/control/resume', methods=['POST'])
def resume_training():
    """Resume training."""
    return jsonify({'status': 'success', 'message': 'Training resumed'})


@api_bp.route('/control/stop', methods=['POST'])
def stop_training():
    """Stop training."""
    return jsonify({'status': 'success', 'message': 'Training stopped'})


@api_bp.route('/control/save', methods=['POST'])
def save_model():
    """Save model checkpoint."""
    return jsonify({'status': 'success', 'message': 'Model saved to models/latest/'})


@api_bp.route('/control/load', methods=['POST'])
def load_model():
    """Load model checkpoint (default: latest)."""
    return jsonify({'status': 'success', 'message': 'Model loaded from models/latest/'})


@api_bp.route('/control/load/<mode>', methods=['POST'])
def load_model_by_mode(mode):
    """
    Load model checkpoint by mode.

    Modes:
        latest  — load from models/latest/
        best    — load from models/best/
        archive — load from models/archive/ (requires ?episode=N query param)
    """
    if mode not in ('latest', 'best', 'archive'):
        return jsonify({'status': 'error', 'message': f'Invalid mode: {mode}'}), 400

    if mode == 'archive':
        episode = request.args.get('episode', type=int)
        if episode is None:
            return jsonify({'status': 'error', 'message': 'Missing episode query param'}), 400
        return jsonify({'status': 'success', 'message': f'Model loaded from models/archive/checkpoint_ep{episode}.pt'})

    return jsonify({'status': 'success', 'message': f'Model loaded from models/{mode}/'})


# ─── Model Archive Endpoint ─────────────────────────────────────────────────────

@api_bp.route('/model/archives', methods=['GET'])
def get_model_archives():
    """Get list of archived model checkpoints."""
    store = get_dummy_store()
    model_info = store.get_model_info()
    return jsonify(model_info.get('archive_history', []))
