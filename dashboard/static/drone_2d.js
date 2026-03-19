/**
 * 2D Drone Visualization — Dark Theme
 * ====================================
 * Real-time 2D top-down view of drone position, obstacles, target, and flight path.
 * Uses Plotly with a dark theme matching the dashboard.
 */

// ─── Dark Plotly Theme Colors ──────────────────────────────────────────────────
const COLORS_2D = {
    bg:          'rgba(10, 14, 26, 0)',
    paper:       'rgba(10, 14, 26, 0)',
    grid:        'rgba(255, 255, 255, 0.06)',
    axis:        '#5a6478',
    title:       '#e8ecf4',
    text:        '#8a94a8',
    drone:       '#00c8ff',
    droneLine:   '#0891b2',
    target:      '#34d399',
    targetLine:  '#059669',
    obstacle:    'rgba(248, 113, 113, 0.6)',
    obstacleLine:'#dc2626',
    path:        'rgba(0, 200, 255, 0.35)',
    velocity:    'rgba(52, 211, 153, 0.8)',
};

let drone2dInitialized = false;

/**
 * Initialize 2D visualization with empty dark-themed plot.
 */
function init2DVisualization() {
    const container = document.getElementById('drone-2d-viz');
    if (!container) return;

    const layout = get2DLayout([-50, 50], [-50, 50]);
    Plotly.newPlot(container, [], layout, {
        responsive: true,
        displayModeBar: false,
    });
    drone2dInitialized = true;
}

/**
 * Build 2D Plotly layout.
 */
function get2DLayout(xRange, yRange) {
    return {
        xaxis: {
            title: { text: 'X Position (m)', font: { color: COLORS_2D.axis, size: 11 } },
            range: xRange,
            gridcolor: COLORS_2D.grid,
            zerolinecolor: COLORS_2D.grid,
            tickfont: { color: COLORS_2D.axis, size: 10 },
            linecolor: COLORS_2D.grid,
        },
        yaxis: {
            title: { text: 'Y Position (m)', font: { color: COLORS_2D.axis, size: 11 } },
            range: yRange,
            gridcolor: COLORS_2D.grid,
            zerolinecolor: COLORS_2D.grid,
            tickfont: { color: COLORS_2D.axis, size: 10 },
            linecolor: COLORS_2D.grid,
            scaleanchor: 'x',
        },
        hovermode: 'closest',
        showlegend: true,
        legend: {
            x: 0.01, y: 0.99,
            bgcolor: 'rgba(15, 22, 41, 0.85)',
            bordercolor: 'rgba(0, 180, 255, 0.15)',
            borderwidth: 1,
            font: { color: COLORS_2D.text, size: 10 },
        },
        plot_bgcolor: COLORS_2D.bg,
        paper_bgcolor: COLORS_2D.paper,
        margin: { l: 55, r: 20, t: 15, b: 50 },
        dragmode: 'pan',
    };
}

/**
 * Update 2D visualization with new data from API.
 */
function update2DVisualization(droneData, obstacles, target, flightPath) {
    if (!drone2dInitialized) init2DVisualization();

    const container = document.getElementById('drone-2d-viz');
    if (!container) return;

    const dronePos = droneData.position;
    const traces = [];

    // ── Flight path trail ──
    if (flightPath && flightPath.length > 1) {
        traces.push({
            x: flightPath.map(p => p.x),
            y: flightPath.map(p => p.y),
            mode: 'lines',
            name: 'Flight Path',
            line: {
                color: COLORS_2D.path,
                width: 2.5,
                shape: 'spline',
            },
            hoverinfo: 'skip',
        });
    }

    // ── Velocity direction arrow ──
    if (droneData.velocity && droneData.velocity > 0.3) {
        const yawRad = ((droneData.yaw || 0) * Math.PI) / 180;
        const arrowLen = Math.min(10, droneData.velocity * 3);
        const ax = dronePos.x + arrowLen * Math.cos(yawRad);
        const ay = dronePos.y + arrowLen * Math.sin(yawRad);

        traces.push({
            x: [dronePos.x, ax],
            y: [dronePos.y, ay],
            mode: 'lines+markers',
            name: 'Velocity',
            line: { color: COLORS_2D.velocity, width: 3 },
            marker: {
                size: [0, 10],
                symbol: ['circle', 'triangle-up'],
                color: COLORS_2D.velocity,
            },
            hoverinfo: 'skip',
        });
    }

    // ── Obstacles ──
    if (obstacles && obstacles.length > 0) {
        // Draw obstacle radius circles using shapes
        const obsX = [], obsY = [], obsText = [];
        obstacles.forEach((obs, idx) => {
            obsX.push(obs.x);
            obsY.push(obs.y);
            obsText.push(
                `<b>Obstacle ${idx + 1}</b><br>` +
                `Position: (${obs.x.toFixed(1)}, ${obs.y.toFixed(1)})<br>` +
                `Radius: ${(obs.radius || 3).toFixed(1)} m`
            );
        });

        traces.push({
            x: obsX,
            y: obsY,
            mode: 'markers',
            name: 'Obstacles',
            marker: {
                size: obstacles.map(o => Math.max(14, (o.radius || 3) * 3.5)),
                color: COLORS_2D.obstacle,
                symbol: 'circle',
                line: { color: COLORS_2D.obstacleLine, width: 2 },
            },
            text: obsText,
            hoverinfo: 'text',
        });
    }

    // ── Target ──
    if (target) {
        const dist = Math.sqrt(
            Math.pow(dronePos.x - target.x, 2) +
            Math.pow(dronePos.y - target.y, 2)
        );

        traces.push({
            x: [target.x],
            y: [target.y],
            mode: 'markers+text',
            name: 'Target',
            marker: {
                size: 18,
                color: COLORS_2D.target,
                symbol: 'star',
                line: { color: COLORS_2D.targetLine, width: 2 },
            },
            text: [`${dist.toFixed(1)}m`],
            textfont: { color: COLORS_2D.target, size: 10 },
            textposition: 'top center',
            hoverinfo: 'text',
            hovertext: [
                `<b>Target</b><br>` +
                `Position: (${target.x.toFixed(1)}, ${target.y.toFixed(1)})<br>` +
                `Distance: ${dist.toFixed(1)} m`
            ],
        });

        // Dotted line from drone to target
        traces.push({
            x: [dronePos.x, target.x],
            y: [dronePos.y, target.y],
            mode: 'lines',
            name: 'To Target',
            line: { color: 'rgba(52, 211, 153, 0.25)', width: 1.5, dash: 'dot' },
            hoverinfo: 'skip',
            showlegend: false,
        });
    }

    // ── Drone marker ──
    traces.push({
        x: [dronePos.x],
        y: [dronePos.y],
        mode: 'markers',
        name: 'Drone',
        marker: {
            size: 18,
            color: COLORS_2D.drone,
            symbol: 'diamond',
            line: { color: COLORS_2D.droneLine, width: 2 },
        },
        hovertext: [
            `<b>Drone</b><br>` +
            `X: ${dronePos.x.toFixed(2)} m<br>` +
            `Y: ${dronePos.y.toFixed(2)} m<br>` +
            `Z: ${(dronePos.z || 0).toFixed(2)} m<br>` +
            `Speed: ${(droneData.velocity || 0).toFixed(2)} m/s`
        ],
        hoverinfo: 'text',
    });

    // ── Dynamic axis range ──
    const allX = [dronePos.x];
    const allY = [dronePos.y];
    if (flightPath) flightPath.forEach(p => { allX.push(p.x); allY.push(p.y); });
    if (target) { allX.push(target.x); allY.push(target.y); }
    if (obstacles) obstacles.forEach(o => { allX.push(o.x); allY.push(o.y); });

    const margin = 15;
    let xMin = Math.min(...allX) - margin;
    let xMax = Math.max(...allX) + margin;
    let yMin = Math.min(...allY) - margin;
    let yMax = Math.max(...allY) + margin;

    // Ensure min range
    if (xMax - xMin < 40) { const c = (xMin + xMax) / 2; xMin = c - 20; xMax = c + 20; }
    if (yMax - yMin < 40) { const c = (yMin + yMax) / 2; yMin = c - 20; yMax = c + 20; }

    const layout = get2DLayout([xMin, xMax], [yMin, yMax]);
    Plotly.react(container, traces, layout, { responsive: true, displayModeBar: false });
}

/**
 * Clear 2D visualization path history.
 */
function clear2DPath() {
    // Path is now server-side; this clears the local display
    const container = document.getElementById('drone-2d-viz');
    if (container) init2DVisualization();
}
