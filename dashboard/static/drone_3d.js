/**
 * 3D Drone Visualization — Dark Theme
 * ====================================
 * Real-time 3D visualization of drone position, altitude, orientation,
 * obstacles, target, and flight path. Uses Plotly with a dark theme.
 */

// ─── Dark Plotly Theme Colors ──────────────────────────────────────────────────
const COLORS_3D = {
    bg:           '#0a0e1a',
    grid:         'rgba(255, 255, 255, 0.06)',
    axis:         '#5a6478',
    title:        '#e8ecf4',
    text:         '#8a94a8',
    drone:        '#00c8ff',
    droneLine:    '#0891b2',
    target:       '#34d399',
    targetLine:   '#059669',
    obstacle:     'rgba(248, 113, 113, 0.6)',
    obstacleLine: '#dc2626',
    path:         'rgba(0, 200, 255, 0.45)',
    heading:      'rgba(52, 211, 153, 0.8)',
    pitch:        'rgba(251, 191, 36, 0.7)',
    altLine:      'rgba(0, 200, 255, 0.15)',
    targetDash:   'rgba(52, 211, 153, 0.2)',
    ground:       'rgba(0, 200, 255, 0.2)',
};

let drone3dInitialized = false;

/**
 * Initialize 3D visualization with empty dark-themed plot.
 */
function init3DVisualization() {
    const container = document.getElementById('drone-3d-viz');
    if (!container) return;

    const layout = get3DLayout([-50, 50], [-50, 50], [0, 60]);
    Plotly.newPlot(container, [], layout, {
        responsive: true,
        displayModeBar: false,
    });
    drone3dInitialized = true;
}

/**
 * Build 3D Plotly layout.
 */
function get3DLayout(xRange, yRange, zRange) {
    const sceneAxis = (title, range) => ({
        title: { text: title, font: { color: COLORS_3D.axis, size: 11 } },
        range: range,
        gridcolor: COLORS_3D.grid,
        zerolinecolor: COLORS_3D.grid,
        tickfont: { color: COLORS_3D.axis, size: 9 },
        backgroundcolor: COLORS_3D.bg,
        showbackground: true,
        linecolor: COLORS_3D.grid,
    });

    return {
        scene: {
            xaxis: sceneAxis('X (m)', xRange),
            yaxis: sceneAxis('Y (m)', yRange),
            zaxis: sceneAxis('Altitude (m)', zRange),
            camera: { eye: { x: 1.6, y: 1.6, z: 1.1 } },
            aspectmode: 'manual',
            aspectratio: { x: 1, y: 1, z: 0.7 },
        },
        hovermode: 'closest',
        showlegend: true,
        legend: {
            x: 0.01, y: 0.99,
            bgcolor: 'rgba(15, 22, 41, 0.85)',
            bordercolor: 'rgba(0, 180, 255, 0.15)',
            borderwidth: 1,
            font: { color: COLORS_3D.text, size: 10 },
        },
        paper_bgcolor: 'rgba(10, 14, 26, 0)',
        margin: { l: 10, r: 10, t: 10, b: 10 },
    };
}

/**
 * Update 3D visualization with new data from API.
 */
function update3DVisualization(droneData, obstacles, target, flightPath) {
    if (!drone3dInitialized) init3DVisualization();

    const container = document.getElementById('drone-3d-viz');
    if (!container) return;

    const dronePos = droneData.position;
    const altitude = dronePos.z || droneData.altitude || 0;
    const traces = [];

    // ── 3D Flight path trail ──
    if (flightPath && flightPath.length > 1) {
        // Color gradient based on altitude
        const zValues = flightPath.map(p => p.z || 0);
        traces.push({
            x: flightPath.map(p => p.x),
            y: flightPath.map(p => p.y),
            z: zValues,
            type: 'scatter3d',
            mode: 'lines',
            name: 'Flight Path',
            line: {
                color: zValues,
                colorscale: [[0, 'rgba(0,100,255,0.3)'], [1, 'rgba(0,220,255,0.8)']],
                width: 5,
            },
            hoverinfo: 'skip',
        });
    }

    // ── Altitude line (ground to drone) ──
    traces.push({
        x: [dronePos.x, dronePos.x],
        y: [dronePos.y, dronePos.y],
        z: [0, altitude],
        type: 'scatter3d',
        mode: 'lines',
        name: 'Altitude',
        line: { color: COLORS_3D.altLine, width: 2, dash: 'dot' },
        hoverinfo: 'skip',
        showlegend: false,
    });

    // ── Ground shadow marker ──
    traces.push({
        x: [dronePos.x],
        y: [dronePos.y],
        z: [0],
        type: 'scatter3d',
        mode: 'markers',
        name: 'Ground Shadow',
        marker: { size: 6, color: COLORS_3D.ground, symbol: 'circle' },
        hoverinfo: 'skip',
        showlegend: false,
    });

    // ── Orientation vectors ──
    const roll  = ((droneData.roll  || 0) * Math.PI) / 180;
    const pitch = ((droneData.pitch || 0) * Math.PI) / 180;
    const yaw   = ((droneData.yaw   || 0) * Math.PI) / 180;

    // Heading (yaw) vector
    if (droneData.velocity && droneData.velocity > 0.3) {
        const arrowLen = Math.min(15, droneData.velocity * 3);
        const hx = dronePos.x + arrowLen * Math.cos(yaw);
        const hy = dronePos.y + arrowLen * Math.sin(yaw);

        traces.push({
            x: [dronePos.x, hx],
            y: [dronePos.y, hy],
            z: [altitude, altitude],
            type: 'scatter3d',
            mode: 'lines+markers',
            name: 'Heading',
            line: { color: COLORS_3D.heading, width: 4 },
            marker: { size: [0, 5], color: COLORS_3D.heading },
            hoverinfo: 'skip',
        });
    }

    // Pitch vector
    const pitchLen = 8;
    const pz = altitude + pitchLen * Math.sin(pitch);
    const pd  = pitchLen * Math.cos(pitch);
    const px = dronePos.x + pd * Math.cos(yaw);
    const py = dronePos.y + pd * Math.sin(yaw);

    traces.push({
        x: [dronePos.x, px],
        y: [dronePos.y, py],
        z: [altitude, pz],
        type: 'scatter3d',
        mode: 'lines',
        name: 'Pitch',
        line: { color: COLORS_3D.pitch, width: 2 },
        hoverinfo: 'skip',
    });

    // ── Obstacles in 3D ──
    if (obstacles && obstacles.length > 0) {
        const ox = [], oy = [], oz = [], oText = [];
        obstacles.forEach((obs, idx) => {
            const h = obs.z || obs.height || 10;
            ox.push(obs.x);
            oy.push(obs.y);
            oz.push(h);
            oText.push(
                `<b>Obstacle ${idx + 1}</b><br>` +
                `X: ${obs.x.toFixed(1)}, Y: ${obs.y.toFixed(1)}<br>` +
                `Height: ${h.toFixed(1)} m<br>` +
                `Radius: ${(obs.radius || 3).toFixed(1)} m`
            );
        });

        // Obstacle centers
        traces.push({
            x: ox, y: oy, z: oz,
            type: 'scatter3d',
            mode: 'markers',
            name: 'Obstacles',
            marker: {
                size: obstacles.map(o => Math.max(8, (o.radius || 3) * 2.5)),
                color: COLORS_3D.obstacle,
                symbol: 'circle',
                line: { color: COLORS_3D.obstacleLine, width: 1 },
            },
            text: oText,
            hoverinfo: 'text',
        });

        // Obstacle pillars (ground to height)
        obstacles.forEach((obs, idx) => {
            const h = obs.z || obs.height || 10;
            traces.push({
                x: [obs.x, obs.x],
                y: [obs.y, obs.y],
                z: [0, h],
                type: 'scatter3d',
                mode: 'lines',
                line: { color: 'rgba(248, 113, 113, 0.2)', width: 2 },
                hoverinfo: 'skip',
                showlegend: false,
            });
        });
    }

    // ── Target in 3D ──
    if (target) {
        const tz = target.z || 20;
        const dist = Math.sqrt(
            Math.pow(dronePos.x - target.x, 2) +
            Math.pow(dronePos.y - target.y, 2) +
            Math.pow(altitude - tz, 2)
        );

        traces.push({
            x: [target.x],
            y: [target.y],
            z: [tz],
            type: 'scatter3d',
            mode: 'markers+text',
            name: 'Target',
            marker: {
                size: 10,
                color: COLORS_3D.target,
                symbol: 'diamond',
                line: { color: COLORS_3D.targetLine, width: 1 },
            },
            text: [`${dist.toFixed(1)}m`],
            textfont: { color: COLORS_3D.target, size: 10 },
            textposition: 'top center',
            hovertext: [
                `<b>Target</b><br>` +
                `Position: (${target.x.toFixed(1)}, ${target.y.toFixed(1)}, ${tz.toFixed(1)})<br>` +
                `Distance: ${dist.toFixed(1)} m`
            ],
            hoverinfo: 'text',
        });

        // Dashed line to target
        traces.push({
            x: [dronePos.x, target.x],
            y: [dronePos.y, target.y],
            z: [altitude, tz],
            type: 'scatter3d',
            mode: 'lines',
            name: 'To Target',
            line: { color: COLORS_3D.targetDash, width: 2, dash: 'dot' },
            hoverinfo: 'skip',
            showlegend: false,
        });
    }

    // ── Drone marker ──
    traces.push({
        x: [dronePos.x],
        y: [dronePos.y],
        z: [altitude],
        type: 'scatter3d',
        mode: 'markers',
        name: 'Drone',
        marker: {
            size: 10,
            color: COLORS_3D.drone,
            symbol: 'diamond',
            line: { color: COLORS_3D.droneLine, width: 2 },
        },
        hovertext: [
            `<b>Drone</b><br>` +
            `X: ${dronePos.x.toFixed(2)} m<br>` +
            `Y: ${dronePos.y.toFixed(2)} m<br>` +
            `Alt: ${altitude.toFixed(2)} m<br>` +
            `Roll: ${(droneData.roll || 0).toFixed(1)}°<br>` +
            `Pitch: ${(droneData.pitch || 0).toFixed(1)}°<br>` +
            `Yaw: ${(droneData.yaw || 0).toFixed(1)}°`
        ],
        hoverinfo: 'text',
    });

    // ── Dynamic scene range ──
    const allX = [dronePos.x], allY = [dronePos.y], allZ = [altitude];
    if (flightPath) flightPath.forEach(p => { allX.push(p.x); allY.push(p.y); allZ.push(p.z || 0); });
    if (target) { allX.push(target.x); allY.push(target.y); allZ.push(target.z || 20); }
    if (obstacles) obstacles.forEach(o => { allX.push(o.x); allY.push(o.y); allZ.push(o.z || o.height || 10); });

    const m = 15;
    let xMin = Math.min(...allX) - m, xMax = Math.max(...allX) + m;
    let yMin = Math.min(...allY) - m, yMax = Math.max(...allY) + m;
    let zMax = Math.max(...allZ, altitude) + 15;

    if (xMax - xMin < 30) { const c = (xMin + xMax) / 2; xMin = c - 15; xMax = c + 15; }
    if (yMax - yMin < 30) { const c = (yMin + yMax) / 2; yMin = c - 15; yMax = c + 15; }

    const layout = get3DLayout([xMin, xMax], [yMin, yMax], [0, zMax]);
    Plotly.react(container, traces, layout, { responsive: true, displayModeBar: false });
}

/**
 * Clear 3D visualization path history.
 */
function clear3DPath() {
    const container = document.getElementById('drone-3d-viz');
    if (container) init3DVisualization();
}
