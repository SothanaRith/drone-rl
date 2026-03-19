#!/usr/bin/env python3
"""
Dashboard Quick Test
====================
Verify dashboard initialization and API endpoints.
"""

import sys
from pathlib import Path

# Add workspace to path
sys.path.insert(0, str(Path(__file__).parent))

from dashboard.app import create_app


def test_dashboard_app():
    """Test dashboard app creation and endpoints."""
    print("\n" + "="*70)
    print("DASHBOARD MODULE TEST")
    print("="*70)

    # Create app
    print("\n→ Creating Flask app...")
    app = create_app()
    print("✓ Flask app created successfully")

    # Test app configuration
    print("\n→ Testing app configuration...")
    assert app is not None, "App creation failed"
    assert app.template_folder is not None, "Template folder not configured"
    assert app.static_folder is not None, "Static folder not configured"
    print("✓ App configuration valid")
    print(f"  - Template folder: {app.template_folder}")
    print(f"  - Static folder: {app.static_folder}")

    # Test API endpoints exist
    print("\n→ Testing GET endpoints...")
    with app.test_client() as client:
        # Test main page
        response = client.get('/')
        assert response.status_code == 200, f"Index page failed: {response.status_code}"
        print("✓ GET / (200 OK)")

        # Test health check
        response = client.get('/health')
        assert response.status_code == 200, f"Health check failed: {response.status_code}"
        assert response.json['status'] == 'ok'
        print("✓ GET /health (200 OK)")

        # Test data API endpoints
        endpoints = [
            '/api/training',
            '/api/drone',
            '/api/action',
            '/api/environment',
            '/api/logs',
            '/api/model',
            '/api/chart-data/rewards',
            '/api/chart-data/losses',
            '/api/chart-data/success-rate',
            '/api/status',
        ]

        for endpoint in endpoints:
            response = client.get(endpoint)
            assert response.status_code == 200, f"{endpoint} failed: {response.status_code}"
            data = response.get_json()
            assert data is not None, f"{endpoint} returned no data"
            print(f"✓ GET {endpoint} (200 OK)")

        # Test control endpoints
        print("\n→ Testing POST control endpoints...")
        control_endpoints = [
            '/api/control/start',
            '/api/control/pause',
            '/api/control/resume',
            '/api/control/stop',
            '/api/control/save',
            '/api/control/load',
        ]

        for endpoint in control_endpoints:
            response = client.post(endpoint)
            assert response.status_code == 200, f"{endpoint} failed: {response.status_code}"
            data = response.get_json()
            assert 'status' in data, f"{endpoint} missing status"
            assert data['status'] == 'success', f"{endpoint} reported failure"
            print(f"✓ POST {endpoint} (200 OK)")

    # Test dummy data
    print("\n→ Testing dummy data generation...")
    from dashboard.utils.dummy_data import get_dummy_store
    store = get_dummy_store()

    metrics = store.get_training_metrics()
    for key in ['current_episode', 'current_reward', 'average_reward', 'collision_count',
                'success_rate', 'current_loss', 'learning_rate', 'total_steps']:
        assert key in metrics, f"Missing training metric: {key}"
    print("✓ Training metrics complete")

    drone = store.get_drone_status()
    for key in ['position', 'velocity', 'yaw', 'altitude', 'target_distance', 'obstacle_distance']:
        assert key in drone, f"Missing drone field: {key}"
    print("✓ Drone status complete")

    action = store.get_action_output()
    for key in ['vx', 'vy', 'vz', 'yaw_rate']:
        assert key in action, f"Missing action field: {key}"
    print("✓ Action output complete")

    env = store.get_environment_status()
    for key in ['simulator_connected', 'mavsdk_connected', 'sensor_status', 'policy_loaded']:
        assert key in env, f"Missing environment field: {key}"
    print("✓ Environment status complete")

    model = store.get_model_info()
    for key in ['checkpoint_name', 'last_save_time', 'total_steps_trained']:
        assert key in model, f"Missing model field: {key}"
    print("✓ Model info complete")

    logs = store.get_logs()
    assert isinstance(logs, list) and len(logs) > 0
    print("✓ Logs generated")

    # Test data update
    print("\n→ Testing dummy data progression...")
    ep_before = store.episode
    store.update()
    assert store.episode > ep_before, "Episode not incremented"
    print(f"✓ Episode progressed: {ep_before} → {store.episode}")

    print("\n" + "="*70)
    print("✓ ALL TESTS PASSED")
    print("="*70)
    print("\n📊 Dashboard is ready!")
    print("\nTo run:  python dashboard/app.py")
    print("Open:    http://localhost:5000")
    print("="*70 + "\n")

    return True


if __name__ == "__main__":
    try:
        success = test_dashboard_app()
        exit(0 if success else 1)
    except Exception as e:
        print(f"\n✗ TEST FAILED: {e}\n")
        import traceback
        traceback.print_exc()
        exit(1)
