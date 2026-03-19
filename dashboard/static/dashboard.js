/**
 * Drone RL Dashboard — Frontend Logic
 * ====================================
 * Handles: auto-refresh, data binding, Chart.js, toast notifications.
 */

// ─── Chart Instances ────────────────────────────────────────────────────────────
let rewardChart = null;
let lossChart = null;
let successChart = null;

// ─── Bootstrap ──────────────────────────────────────────────────────────────────
document.addEventListener('DOMContentLoaded', () => {
    initCharts();
    init2DVisualization();
    init3DVisualization();
    updateDashboard();
    setInterval(updateDashboard, 3000);
});

// ─── Master Update ──────────────────────────────────────────────────────────────
function updateDashboard() {
    Promise.all([
        fetchTrainingMetrics(),
        fetchDroneStatus(),
        fetchActionOutput(),
        fetchEnvironmentStatus(),
        fetchModelInfo(),
        fetchChartData(),
        fetchLogs(),
        fetchVisualizationData(),
    ]).then(() => {
        const el = document.getElementById('last-updated');
        if (el) el.textContent = 'Updated ' + new Date().toLocaleTimeString();
    }).catch(err => {
        console.error('Dashboard update error:', err);
    });
}

// ─── Data Fetchers ──────────────────────────────────────────────────────────────

function fetchTrainingMetrics() {
    return fetch('/api/training')
        .then(r => r.json())
        .then(data => {
            setText('episode', `${data.current_episode} / ${data.total_episodes}`);
            setText('current-reward', data.current_reward.toFixed(4));
            setText('avg-reward', data.average_reward.toFixed(4));
            setText('loss', data.current_loss.toFixed(6));
            setText('success-rate', data.success_rate.toFixed(2) + '%');
            setText('collisions', data.collision_count);
            setText('lr', data.learning_rate);

            // Color-code reward
            const el = document.getElementById('current-reward');
            el.classList.remove('warn', 'danger');
            if (data.current_reward < -5) el.classList.add('danger');
            else if (data.current_reward < 0) el.classList.add('warn');
        })
        .catch(err => console.error('Training fetch error:', err));
}

function fetchDroneStatus() {
    return fetch('/api/drone')
        .then(r => r.json())
        .then(data => {
            setText('pos-x', data.position.x.toFixed(2));
            setText('pos-y', data.position.y.toFixed(2));
            setText('pos-z', data.position.z.toFixed(2));
            setText('velocity', data.velocity.toFixed(2) + ' m/s');
            setText('yaw', data.yaw.toFixed(2) + '°');
            setText('altitude', data.altitude.toFixed(2) + ' m');
            setText('target-dist', data.target_distance.toFixed(2) + ' m');
            setText('obstacle-dist', data.obstacle_distance.toFixed(2) + ' m');

            // Color-code obstacle distance
            const el = document.getElementById('obstacle-dist');
            el.classList.remove('warn', 'danger');
            if (data.obstacle_distance < 5) el.classList.add('danger');
            else if (data.obstacle_distance < 15) el.classList.add('warn');

            // Update telemetry strip
            setText('tel-position',
                `${data.position.x.toFixed(2)}, ${data.position.y.toFixed(2)}, ${data.position.z.toFixed(2)}`);
            setText('tel-altitude', data.altitude.toFixed(2));
            setText('tel-speed', data.velocity.toFixed(2));
            setText('tel-orientation',
                `R: ${(data.roll || 0).toFixed(1)}° P: ${(data.pitch || 0).toFixed(1)}° Y: ${(data.yaw || 0).toFixed(1)}°`);
        })
        .catch(err => console.error('Drone fetch error:', err));
}

function fetchActionOutput() {
    return fetch('/api/action')
        .then(r => r.json())
        .then(data => {
            setText('action-vx', data.vx.toFixed(4) + ' m/s');
            setText('action-vy', data.vy.toFixed(4) + ' m/s');
            setText('action-vz', data.vz.toFixed(4) + ' m/s');
            setText('action-yaw', data.yaw_rate.toFixed(4) + ' °/s');
        })
        .catch(err => console.error('Action fetch error:', err));
}

function fetchEnvironmentStatus() {
    return fetch('/api/environment')
        .then(r => r.json())
        .then(data => {
            setStatusDot('dot-sim', 'sim-status', data.simulator_connected, 'Connected', 'Disconnected');
            setStatusDot('dot-mavsdk', 'mavsdk-status', data.mavsdk_connected, 'Connected', 'Disconnected');

            const sensorOk = data.sensor_status === 'OK';
            setStatusDot('dot-sensor', 'sensor-status', sensorOk, 'OK', data.sensor_status);

            setStatusDot('dot-policy', 'policy-status', data.policy_loaded, 'Loaded', 'Not Loaded');
        })
        .catch(err => console.error('Environment fetch error:', err));
}

function fetchModelInfo() {
    return fetch('/api/model')
        .then(r => r.json())
        .then(data => {
            setText('checkpoint-name', data.checkpoint_name);
            setText('total-steps', data.total_steps_trained.toLocaleString());

            // Human-readable time diff
            const saveTime = new Date(data.last_save_time);
            const diffSec = Math.floor((Date.now() - saveTime.getTime()) / 1000);
            let timeStr = 'Just now';
            if (diffSec >= 3600) timeStr = Math.floor(diffSec / 3600) + 'h ago';
            else if (diffSec >= 60) timeStr = Math.floor(diffSec / 60) + 'm ago';
            setText('last-save', timeStr);
        })
        .catch(err => console.error('Model fetch error:', err));
}

function fetchLogs() {
    return fetch('/api/logs')
        .then(r => r.json())
        .then(data => {
            const panel = document.getElementById('logsPanel');
            if (!panel) return;
            panel.innerHTML = '';

            if (!data.length) {
                panel.innerHTML = '<div class="log-entry">No logs yet</div>';
                return;
            }

            data.forEach(log => {
                const div = document.createElement('div');
                div.className = 'log-entry ' + log.type;
                const time = new Date(log.timestamp).toLocaleTimeString();
                div.innerHTML = `<span class="log-time">[${time}]</span> ${log.message}`;
                panel.appendChild(div);
            });

            // Auto-scroll to bottom
            panel.scrollTop = panel.scrollHeight;
        })
        .catch(err => console.error('Logs fetch error:', err));
}

function fetchChartData() {
    return Promise.all([
        fetch('/api/chart-data/rewards').then(r => r.json()),
        fetch('/api/chart-data/losses').then(r => r.json()),
        fetch('/api/chart-data/success-rate').then(r => r.json()),
    ]).then(([rewards, losses, successRates]) => {
        updateChart(rewardChart, rewards, 'episode', 'reward');
        updateChart(lossChart, losses, 'episode', 'loss');
        updateChart(successChart, successRates, 'episode', 'success_rate');
    }).catch(err => console.error('Chart fetch error:', err));
}

// ─── Helpers ────────────────────────────────────────────────────────────────────

function setText(id, value) {
    const el = document.getElementById(id);
    if (!el) return;
    const str = String(value);
    if (el.textContent !== str) {
        el.textContent = str;
        el.classList.remove('value-updated');
        void el.offsetWidth;           // trigger reflow for re-animation
        el.classList.add('value-updated');
    }
}

function setStatusDot(dotId, valueId, isOk, okText, failText) {
    const dot = document.getElementById(dotId);
    const val = document.getElementById(valueId);
    if (dot) {
        dot.classList.toggle('offline', !isOk);
        dot.classList.toggle('warning', false);
    }
    if (val) val.textContent = isOk ? okText : failText;
}

// ─── Charts ─────────────────────────────────────────────────────────────────────

function initCharts() {
    const shared = {
        responsive: true,
        maintainAspectRatio: false,
        animation: { duration: 400 },
        plugins: {
            legend: {
                labels: {
                    color: '#8a94a8',
                    font: { family: "'Inter', sans-serif", size: 11 },
                    boxWidth: 12,
                },
            },
        },
        scales: {
            x: {
                ticks: { color: '#5a6478', font: { size: 10 } },
                grid: { color: 'rgba(255,255,255,0.03)' },
            },
            y: {
                ticks: { color: '#5a6478', font: { size: 10 } },
                grid: { color: 'rgba(255,255,255,0.03)' },
            },
        },
    };

    rewardChart = createChart('rewardChart', 'Episode Reward', '#34d399', 'rgba(52,211,153,0.08)', shared);
    lossChart = createChart('lossChart', 'Training Loss', '#f87171', 'rgba(248,113,113,0.08)', shared);
    successChart = createChart('successChart', 'Success Rate (%)', '#00c8ff', 'rgba(0,200,255,0.08)', shared);
}

function createChart(canvasId, label, color, bgColor, options) {
    const ctx = document.getElementById(canvasId);
    if (!ctx) return null;
    return new Chart(ctx, {
        type: 'line',
        data: {
            labels: [],
            datasets: [{
                label: label,
                data: [],
                borderColor: color,
                backgroundColor: bgColor,
                borderWidth: 2,
                tension: 0.35,
                pointRadius: 2,
                pointHoverRadius: 5,
                pointBackgroundColor: color,
                fill: true,
            }],
        },
        options: options,
    });
}

function updateChart(chart, data, labelKey, valueKey) {
    if (!chart || !data) return;
    const sliced = data.slice(-30);
    chart.data.labels = sliced.map(d => 'Ep ' + d[labelKey]);
    chart.data.datasets[0].data = sliced.map(d => d[valueKey]);
    chart.update('none');
}

// ─── Visualization Fetchers ────────────────────────────────────────────────────────

function fetchVisualizationData() {
    return Promise.all([
        fetch('/api/visualization/2d')
            .then(r => r.json())
            .then(data => {
                if (data && typeof update2DVisualization === 'function') {
                    update2DVisualization(data.drone, data.obstacles, data.target, data.flight_path || []);
                }
            })
            .catch(err => console.error('2D viz fetch error:', err)),

        fetch('/api/visualization/3d')
            .then(r => r.json())
            .then(data => {
                if (data && typeof update3DVisualization === 'function') {
                    update3DVisualization(data.drone, data.obstacles, data.target, data.flight_path || []);
                }
            })
            .catch(err => console.error('3D viz fetch error:', err)),
    ]);
}

// ─── Control Actions ────────────────────────────────────────────────────────────

function controlAction(action) {
    if (action === 'stop' && !confirm('Stop training? This will end the current session.')) return;

    fetch('/api/control/' + action, { method: 'POST' })
        .then(r => r.json())
        .then(data => showToast(data.message, 'success'))
        .catch(err => showToast('Error: ' + err.message, 'error'));
}

// ─── Toast System ───────────────────────────────────────────────────────────────

function showToast(message, type = 'success') {
    const container = document.getElementById('toastContainer');
    if (!container) return;

    const toast = document.createElement('div');
    toast.className = 'toast ' + type;
    toast.textContent = message;
    container.appendChild(toast);

    setTimeout(() => {
        toast.classList.add('fade-out');
        toast.addEventListener('animationend', () => toast.remove());
    }, 3000);
}
