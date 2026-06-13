// ============================================================================
// Smart Home Energy Monitoring System — Dashboard JavaScript
// ============================================================================
// This script handles:
//   - Fetching real-time data from the Python simulation backend
//   - Updating gauge widgets with smooth animations
//   - Rendering Chart.js line/bar charts
//   - Displaying active appliances
//   - Managing alert banners and alert log
//   - Clock and status updates
// ============================================================================

// --------------------------------------------------------------------------
// Configuration
// --------------------------------------------------------------------------
const CONFIG = {
    dataUrl: '/api/data',          // Backend API endpoint
    pollInterval: 2000,            // Poll every 2 seconds (matches simulation)
    maxChartPoints: 30,            // Max data points on chart
    gaugeAnimDuration: 800,        // Gauge animation duration (ms)
    currency: '₹',
};

// --------------------------------------------------------------------------
// DOM Element References
// --------------------------------------------------------------------------
const DOM = {
    // Gauges
    voltageValue:   document.getElementById('value-voltage'),
    currentValue:   document.getElementById('value-current'),
    powerValue:     document.getElementById('value-power'),
    energyValue:    document.getElementById('value-energy'),
    voltageRing:    document.getElementById('gauge-ring-voltage'),
    currentRing:    document.getElementById('gauge-ring-current'),
    powerRing:      document.getElementById('gauge-ring-power'),
    energyRing:     document.getElementById('gauge-ring-energy'),

    // Summary
    costValue:      document.getElementById('value-cost'),
    monthlyValue:   document.getElementById('value-monthly'),
    peakValue:      document.getElementById('value-peak'),
    readingsValue:  document.getElementById('value-readings'),

    // Status
    systemStatus:   document.getElementById('system-status'),
    modeDisplay:    document.getElementById('mode-display'),
    clock:          document.getElementById('clock'),

    // Alerts
    alertBanner:    document.getElementById('alert-banner'),
    alertIcon:      document.getElementById('alert-icon'),
    alertText:      document.getElementById('alert-text'),
    alertDismiss:   document.getElementById('alert-dismiss'),
    alertCritical:  document.getElementById('alert-critical-count'),
    alertWarning:   document.getElementById('alert-warning-count'),
    alertNormal:    document.getElementById('alert-normal-count'),
    alertLog:       document.getElementById('alert-log'),

    // Appliances
    applianceList:  document.getElementById('appliance-list'),
};

// --------------------------------------------------------------------------
// State
// --------------------------------------------------------------------------
let powerChart = null;
let energyChart = null;
let lastAlertSeverity = 'NORMAL';
let alertLogEntries = [];
let isFirstLoad = true;

// --------------------------------------------------------------------------
// Initialization
// --------------------------------------------------------------------------
document.addEventListener('DOMContentLoaded', () => {
    initCharts();
    startClock();
    startPolling();

    // Dismiss alert banner on click
    DOM.alertDismiss.addEventListener('click', () => {
        DOM.alertBanner.style.display = 'none';
    });
});

// --------------------------------------------------------------------------
// Clock
// --------------------------------------------------------------------------
function startClock() {
    function updateClock() {
        const now = new Date();
        DOM.clock.textContent = now.toLocaleTimeString('en-IN', {
            hour: '2-digit',
            minute: '2-digit',
            second: '2-digit',
            hour12: false,
        });
    }
    updateClock();
    setInterval(updateClock, 1000);
}

// --------------------------------------------------------------------------
// Data Polling
// --------------------------------------------------------------------------
function startPolling() {
    fetchData();  // Initial fetch
    setInterval(fetchData, CONFIG.pollInterval);
}

async function fetchData() {
    try {
        const response = await fetch(CONFIG.dataUrl, { cache: 'no-store' });

        if (!response.ok) {
            setStatus('connecting', 'Waiting for data...');
            return;
        }

        const data = await response.json();

        if (data.error) {
            setStatus('connecting', data.error);
            return;
        }

        setStatus('live', 'Live');
        updateDashboard(data);

    } catch (error) {
        setStatus('error', 'Connection Lost');
    }
}

// --------------------------------------------------------------------------
// Status Badge
// --------------------------------------------------------------------------
function setStatus(state, text) {
    const dot = DOM.systemStatus.querySelector('.status-dot');
    const label = DOM.systemStatus.querySelector('.status-text');

    dot.className = 'status-dot';
    if (state === 'live') dot.classList.add('live');
    if (state === 'error') dot.classList.add('error');

    label.textContent = text;
}

// --------------------------------------------------------------------------
// Dashboard Update (Main)
// --------------------------------------------------------------------------
function updateDashboard(data) {
    if (!data || !data.current_reading) return;

    const reading = data.current_reading;
    const alert = data.alert || {};
    const daily = data.daily_summary || {};
    const monthly = data.monthly_estimate || {};
    const history = data.history || {};

    // --- Update Gauges ---
    updateGauge('voltage', reading.voltage, 200, 260);
    updateGauge('current', reading.current, 0, 30);
    updateGauge('power', reading.power, 0, 4000);
    updateGauge('energy', reading.cumulative_energy, 0, 15);

    // --- Update Summary Cards ---
    animateValue(DOM.costValue, `${CONFIG.currency}${reading.cumulative_cost.toFixed(2)}`);
    animateValue(DOM.monthlyValue, `${CONFIG.currency}${(monthly.estimated_monthly_cost || 0).toFixed(2)}`);
    animateValue(DOM.peakValue, `${(daily.peak_power || 0).toFixed(0)} W`);
    animateValue(DOM.readingsValue, `${data.total_readings || 0}`);

    // --- Update Mode ---
    DOM.modeDisplay.textContent = data.mode || '—';

    // --- Update Charts ---
    updatePowerChart(history);
    updateEnergyChart(history);

    // --- Update Appliances ---
    updateAppliances(data.active_appliances || []);

    // --- Update Alerts ---
    updateAlerts(alert, data.alert_summary || {});

    isFirstLoad = false;
}

// --------------------------------------------------------------------------
// Gauge Update
// --------------------------------------------------------------------------
function updateGauge(name, value, min, max) {
    const circumference = 314.16; // 2 * PI * 50
    const percentage = Math.min(Math.max((value - min) / (max - min), 0), 1);
    const offset = circumference * (1 - percentage);

    const ring = DOM[`${name}Ring`];
    const display = DOM[`${name}Value`];

    if (ring) {
        ring.style.strokeDashoffset = offset;
    }

    if (display) {
        // Format value based on type
        let formatted;
        if (name === 'voltage') formatted = value.toFixed(1);
        else if (name === 'current') formatted = value.toFixed(2);
        else if (name === 'power') formatted = value.toFixed(0);
        else if (name === 'energy') formatted = value.toFixed(4);
        else formatted = value.toFixed(2);

        display.textContent = formatted;
    }

    // Color the gauge based on thresholds (power gauge)
    if (name === 'power' && ring) {
        if (value >= 3500) {
            ring.style.stroke = '#ef4444';  // Red for critical
        } else if (value >= 2000) {
            ring.style.stroke = '#f59e0b';  // Yellow for warning
        } else {
            ring.style.stroke = '#f59e0b';  // Default yellow
        }
    }
}

// --------------------------------------------------------------------------
// Value Animation
// --------------------------------------------------------------------------
function animateValue(element, newValue) {
    if (element.textContent !== newValue) {
        element.textContent = newValue;
        element.classList.add('changed');
        setTimeout(() => element.classList.remove('changed'), 500);
    }
}

// --------------------------------------------------------------------------
// Chart.js Initialization
// --------------------------------------------------------------------------
function initCharts() {
    const commonOptions = {
        responsive: true,
        maintainAspectRatio: false,
        animation: false,  // Disable animation — data is replaced wholesale each poll
        plugins: {
            legend: {
                labels: {
                    color: '#94a3b8',
                    font: { family: "'Inter', sans-serif", size: 11 },
                    padding: 16,
                    usePointStyle: true,
                    pointStyleWidth: 8,
                },
            },
            tooltip: {
                backgroundColor: 'rgba(17, 24, 39, 0.95)',
                titleColor: '#f1f5f9',
                bodyColor: '#94a3b8',
                borderColor: 'rgba(255,255,255,0.1)',
                borderWidth: 1,
                cornerRadius: 8,
                padding: 12,
                titleFont: { family: "'Inter', sans-serif", weight: 600 },
                bodyFont: { family: "'JetBrains Mono', monospace", size: 12 },
            },
        },
        scales: {
            x: {
                grid: { color: 'rgba(255,255,255,0.04)', drawBorder: false },
                ticks: {
                    color: '#64748b',
                    font: { family: "'JetBrains Mono', monospace", size: 9 },
                    maxRotation: 45,
                    maxTicksLimit: 10,
                },
            },
            y: {
                grid: { color: 'rgba(255,255,255,0.04)', drawBorder: false },
                ticks: {
                    color: '#64748b',
                    font: { family: "'JetBrains Mono', monospace", size: 10 },
                },
            },
        },
    };

    // Power & Voltage Chart (Line)
    const powerCtx = document.getElementById('chart-power').getContext('2d');
    powerChart = new Chart(powerCtx, {
        type: 'line',
        data: {
            labels: [],
            datasets: [
                {
                    label: 'Power (W)',
                    data: [],
                    borderColor: '#f59e0b',
                    backgroundColor: 'rgba(245, 158, 11, 0.1)',
                    borderWidth: 2,
                    tension: 0.4,
                    fill: true,
                    pointRadius: 2,
                    pointHoverRadius: 5,
                    pointBackgroundColor: '#f59e0b',
                },
                {
                    label: 'Voltage (V)',
                    data: [],
                    borderColor: '#3b82f6',
                    backgroundColor: 'rgba(59, 130, 246, 0.05)',
                    borderWidth: 1.5,
                    tension: 0.4,
                    fill: false,
                    pointRadius: 1,
                    pointHoverRadius: 4,
                    pointBackgroundColor: '#3b82f6',
                    yAxisID: 'y1',
                },
            ],
        },
        options: {
            ...commonOptions,
            scales: {
                ...commonOptions.scales,
                y: {
                    ...commonOptions.scales.y,
                    title: { display: true, text: 'Power (W)', color: '#64748b', font: { size: 10 } },
                },
                y1: {
                    position: 'right',
                    grid: { drawOnChartArea: false },
                    ticks: { color: '#3b82f6', font: { family: "'JetBrains Mono', monospace", size: 10 } },
                    title: { display: true, text: 'Voltage (V)', color: '#3b82f6', font: { size: 10 } },
                },
            },
        },
    });

    // Energy & Cost Chart (Line + Line with area fills for continuity)
    const energyCtx = document.getElementById('chart-energy').getContext('2d');
    energyChart = new Chart(energyCtx, {
        type: 'line',
        data: {
            labels: [],
            datasets: [
                {
                    label: 'Energy (kWh)',
                    data: [],
                    borderColor: '#10b981',
                    backgroundColor: 'rgba(16, 185, 129, 0.15)',
                    borderWidth: 2,
                    tension: 0.4,
                    fill: true,
                    pointRadius: 2,
                    pointHoverRadius: 5,
                    pointBackgroundColor: '#10b981',
                },
                {
                    label: 'Cost (₹)',
                    data: [],
                    borderColor: '#ec4899',
                    backgroundColor: 'rgba(236, 72, 153, 0.1)',
                    borderWidth: 2,
                    tension: 0.4,
                    fill: true,
                    pointRadius: 2,
                    pointHoverRadius: 5,
                    pointBackgroundColor: '#ec4899',
                    yAxisID: 'y1',
                },
            ],
        },
        options: {
            ...commonOptions,
            scales: {
                ...commonOptions.scales,
                y: {
                    ...commonOptions.scales.y,
                    title: { display: true, text: 'Energy (kWh)', color: '#64748b', font: { size: 10 } },
                },
                y1: {
                    position: 'right',
                    grid: { drawOnChartArea: false },
                    ticks: { color: '#ec4899', font: { family: "'JetBrains Mono', monospace", size: 10 } },
                    title: { display: true, text: 'Cost (₹)', color: '#ec4899', font: { size: 10 } },
                },
            },
        },
    });
}

// --------------------------------------------------------------------------
// Chart Updates
// --------------------------------------------------------------------------
function updatePowerChart(history) {
    if (!history || !history.timestamps) return;

    const labels = history.timestamps.map(t => {
        const parts = t.split(' ');
        return parts.length > 1 ? parts[1] : t;
    });

    powerChart.data.labels = labels;
    powerChart.data.datasets[0].data = history.powers || [];
    powerChart.data.datasets[1].data = history.voltages || [];
    powerChart.update('none');  // Instant update — avoids jarring morph when data slides
}

function updateEnergyChart(history) {
    if (!history || !history.timestamps) return;

    const labels = history.timestamps.map(t => {
        const parts = t.split(' ');
        return parts.length > 1 ? parts[1] : t;
    });

    energyChart.data.labels = labels;
    energyChart.data.datasets[0].data = history.energies || [];
    energyChart.data.datasets[1].data = history.costs || [];
    energyChart.update('none');  // Instant update — avoids jarring morph when data slides
}

// --------------------------------------------------------------------------
// Appliance List
// --------------------------------------------------------------------------
function updateAppliances(appliances) {
    if (!appliances || appliances.length === 0) return;

    const categoryIcons = {
        'Lighting': '💡',
        'Cooling': '❄️',
        'Entertainment': '📺',
        'Kitchen': '🍳',
        'Laundry': '👕',
        'Utility': '🔧',
        'Office': '💻',
    };

    DOM.applianceList.innerHTML = appliances.map(app => `
        <div class="appliance-item">
            <div class="appliance-info">
                <span class="appliance-dot"></span>
                <span class="appliance-name">
                    ${categoryIcons[app.category] || '⚡'} ${app.name}
                </span>
                <span class="appliance-category">${app.category}</span>
            </div>
            <span class="appliance-power">${app.power}W</span>
        </div>
    `).join('');
}

// --------------------------------------------------------------------------
// Alert Management
// --------------------------------------------------------------------------
function updateAlerts(alert, summary) {
    // Update summary counts
    DOM.alertCritical.textContent = summary.CRITICAL || 0;
    DOM.alertWarning.textContent = summary.WARNING || 0;
    DOM.alertNormal.textContent = summary.NORMAL || 0;

    // Update alert banner
    if (alert.severity && alert.severity !== 'NORMAL') {
        DOM.alertBanner.style.display = 'flex';
        DOM.alertBanner.className = 'alert-banner';

        if (alert.severity === 'CRITICAL') {
            DOM.alertBanner.classList.add('critical');
            DOM.alertIcon.textContent = '🔴';
        } else if (alert.severity === 'WARNING') {
            DOM.alertBanner.classList.add('warning');
            DOM.alertIcon.textContent = '🟡';
        } else {
            DOM.alertIcon.textContent = '🟠';
        }

        // Clean emoji from message for display
        DOM.alertText.textContent = alert.message
            ? alert.message.replace(/[\u{1F000}-\u{1FFFF}]/gu, '').trim()
            : 'Alert triggered';

    } else {
        DOM.alertBanner.style.display = 'none';
    }

    // Add to alert log (only if severity changed)
    if (alert.severity && alert.severity !== lastAlertSeverity) {
        const time = new Date().toLocaleTimeString('en-IN', {
            hour: '2-digit', minute: '2-digit', second: '2-digit', hour12: false,
        });

        const shortMsg = alert.severity === 'NORMAL'
            ? 'System normal'
            : (alert.message || '').replace(/[\u{1F000}-\u{1FFFF}]/gu, '').trim().substring(0, 60);

        alertLogEntries.unshift({
            time,
            severity: alert.severity.toLowerCase(),
            message: shortMsg,
        });

        // Keep only last 20 entries
        if (alertLogEntries.length > 20) alertLogEntries.pop();

        renderAlertLog();
        lastAlertSeverity = alert.severity;
    }
}

function renderAlertLog() {
    if (alertLogEntries.length === 0) {
        DOM.alertLog.innerHTML = '<div class="alert-log-placeholder">No alerts yet</div>';
        return;
    }

    DOM.alertLog.innerHTML = alertLogEntries.map(entry => `
        <div class="alert-log-entry ${entry.severity}">
            <span class="alert-log-time">${entry.time}</span>
            <span class="alert-log-text">${entry.message}</span>
        </div>
    `).join('');
}
