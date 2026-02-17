// Configuration
const API_BASE_URL = 'http://localhost:5000/api';
const UPDATE_INTERVAL = 5000; // 5 seconds

// DOM Elements
const connectionStatus = document.getElementById('connection-status');
const connectionStatusText = document.getElementById('connection-status-text');
const lastUpdated = document.getElementById('last-updated');
const refreshButton = document.getElementById('refresh-readings');
const machineStatus = document.getElementById('machine-status');
const failureProbabilityBar = document.getElementById('failure-probability-bar');
const failureProbabilityText = document.getElementById('failure-probability');
const alertCount = document.getElementById('alert-count');
const alertsList = document.getElementById('alerts-list');
const noAlerts = document.getElementById('no-alerts');

// Sensor elements
const sensorElements = {
    temperature: document.getElementById('temperature'),
    vibration: document.getElementById('vibration'),
    current: document.getElementById('current'),
    rpm: document.getElementById('rpm'),
    pressure: document.getElementById('pressure')
};

// Gauge charts
let tempGauge, vibrationGauge, currentGauge, rpmGauge;
let sensorHistoryChart;
let updateInterval;
let alerts = [];

// Check if Plotly is loaded
function isPlotlyLoaded() {
    return typeof Plotly !== 'undefined';
}

// Wait for Plotly to be available
function waitForPlotly(maxAttempts = 10, interval = 500) {
    return new Promise((resolve, reject) => {
        let attempts = 0;
        const checkPlotly = () => {
            attempts++;
            if (isPlotlyLoaded()) {
                console.log('Plotly.js loaded successfully');
                resolve(true);
            } else if (attempts >= maxAttempts) {
                console.error('Failed to load Plotly.js after multiple attempts');
                reject(new Error('Plotly.js failed to load'));
            } else {
                console.log(`Waiting for Plotly.js to load... (attempt ${attempts}/${maxAttempts})`);
                setTimeout(checkPlotly, interval);
            }
        };
        checkPlotly();
    });
}

// Initialize the dashboard
document.addEventListener('DOMContentLoaded', function() {
    console.log('DOM fully loaded, initializing dashboard...');
    
    // First ensure Plotly is loaded
    waitForPlotly()
        .then(() => {
            console.log('Initializing dashboard components...');
            
            // Initialize components
            initializeGauges();
            initializeCharts();
            
            // Set up event listeners
            if (refreshButton) {
                refreshButton.addEventListener('click', updateDashboard);
            } else {
                console.error('Refresh button not found');
            }
            
            // Initial data load
            return checkConnection();
        })
        .then(isConnected => {
            if (isConnected) {
                console.log('Connection successful, starting dashboard updates...');
                updateDashboard();
                // Set up auto-refresh only if initial connection is successful
                updateInterval = setInterval(updateDashboard, UPDATE_INTERVAL);
            } else {
                console.error('Initial connection failed, will retry...');
                // Retry connection after delay
                setTimeout(() => checkConnection().then(updateDashboard), 5000);
            }
        })
        .catch(error => {
            console.error('Error initializing dashboard:', error);
            // Show error to user
            const container = document.querySelector('.container');
            if (container) {
                const errorDiv = document.createElement('div');
                errorDiv.className = 'alert alert-danger';
                errorDiv.innerHTML = `
                    <h4>Error Initializing Dashboard</h4>
                    <p>${error.message || 'Unknown error occurred'}</p>
                    <p>Please refresh the page to try again.</p>
                `;
                container.prepend(errorDiv);
            }
        });
});

// Initialize gauge charts
function initializeGauges() {
    try {
        // Temperature Gauge
        tempGauge = createGauge('temp-gauge', 'Temperature', '°C', 0, 120, [
            { from: 0, to: 80, color: 'green' },
            { from: 80, to: 100, color: 'orange' },
            { from: 100, to: 120, color: 'red' }
        ]);
        
        // Vibration Gauge
        vibrationGauge = createGauge('vibration-gauge', 'Vibration', 'mm/s²', 0, 10, [
            { from: 0, to: 3, color: 'green' },
            { from: 3, to: 6, color: 'orange' },
            { from: 6, to: 10, color: 'red' }
        ]);
        
        // Current Gauge
        currentGauge = createGauge('current-gauge', 'Current', 'A', 0, 30, [
            { from: 0, to: 20, color: 'green' },
            { from: 20, to: 25, color: 'orange' },
            { from: 25, to: 30, color: 'red' }
        ]);
        
        // RPM Gauge
        rpmGauge = createGauge('rpm-gauge', 'RPM', '', 1000, 2000, [
            { from: 1000, to: 1500, color: 'red' },
            { from: 1500, to: 1700, color: 'orange' },
            { from: 1700, to: 2000, color: 'green' }
        ]);
    } catch (error) {
        console.error('Error initializing gauges:', error);
    }
}

// Create a gauge chart
function createGauge(elementId, title, unit, min, max, steps) {
    try {
        const data = [
            {
                domain: { x: [0, 1], y: [0, 1] },
                value: 0,
                title: { text: title },
                type: 'indicator',
                mode: 'gauge+number',
                gauge: {
                    axis: { 
                        range: [min, max],
                        tickmode: 'array',
                        tickvals: [min, (min + max) / 2, max],
                        ticktext: [min.toString(), ((min + max) / 2).toString(), max.toString()]
                    },
                    bar: { color: 'darkblue' },
                    steps: steps,
                    threshold: {
                        line: { color: 'red', width: 4 },
                        thickness: 0.75,
                        value: max * 0.8
                    }
                },
                number: { suffix: unit }
            }
        ];
        
        const layout = { 
            width: 150, 
            height: 200,
            margin: { t: 30, b: 10, l: 30, r: 30 },
            font: { size: 10 },
            paper_bgcolor: 'rgba(0,0,0,0)',
            plot_bgcolor: 'rgba(0,0,0,0)'
        };
        
        const config = { 
            staticPlot: true,
            responsive: true
        };
        
        return Plotly.newPlot(document.getElementById(elementId), data, layout, config);
    } catch (error) {
        console.error(`Error creating gauge ${elementId}:`, error);
        return null;
    }
}

// Initialize the sensor history chart
function initializeCharts() {
    const layout = {
        title: 'Sensor Data Over Time',
        xaxis: { title: 'Time' },
        yaxis: { title: 'Value' },
        margin: { t: 30, l: 50, r: 30, b: 50 },
        showlegend: true,
        legend: { orientation: 'h', y: -0.2 }
    };
    
    Plotly.newPlot('sensor-history-chart', [], layout);
}

// Check connection to the API
async function checkConnection() {
    try {
        const response = await fetch(`${API_BASE_URL}/health`);
        const data = await response.json();
        
        if (data.status === 'healthy') {
            connectionStatus.className = 'spinner-border text-success';
            connectionStatusText.textContent = 'Connected';
            connectionStatusText.className = 'text-success';
            return true;
        }
    } catch (error) {
        console.error('Connection error:', error);
    }
    
    connectionStatus.className = 'spinner-border text-danger';
    connectionStatusText.textContent = 'Disconnected';
    connectionStatusText.className = 'text-danger';
    return false;
}

// Update the dashboard with the latest data
async function updateDashboard() {
    if (!await checkConnection()) {
        return;
    }
    
    try {
        // Get the latest sensor data
        const sensorData = await fetchSensorData();
        
        // Update the UI with the new data
        updateSensorReadings(sensorData);
        updateMachineStatus(sensorData);
        updateAlerts(sensorData);
        updateLastUpdated();
        
    } catch (error) {
        console.error('Error updating dashboard:', error);
        showAlert('Error updating dashboard. Please try again.', 'danger');
    }
}

// Fetch sensor data from the API
async function fetchSensorData() {
    try {
        const [sensorResponse, historyResponse] = await Promise.all([
            fetch(`${API_BASE_URL}/sensor-data`),
            fetch(`${API_BASE_URL}/historical-data`)
        ]);
        
        if (!sensorResponse.ok || !historyResponse.ok) {
            throw new Error('Failed to fetch data');
        }
        
        const sensorData = await sensorResponse.json();
        const historyData = await historyResponse.json();
        
        // Process and update the chart with historical data
        updateHistoryChart(historyData);
        
        return sensorData;
        
    } catch (error) {
        console.error('Error fetching sensor data:', error);
        throw error;
    }
}

// Update the sensor readings display
function updateSensorReadings(data) {
    // Update sensor value displays
    Object.keys(sensorElements).forEach(sensor => {
        if (data[sensor] !== undefined) {
            const element = sensorElements[sensor];
            if (element) {
                element.textContent = parseFloat(data[sensor]).toFixed(2);
            }
        }
    });
    
    // Update gauges
    updateGauge(tempGauge, data.temperature || 0);
    updateGauge(vibrationGauge, data.vibration || 0);
    updateGauge(currentGauge, data.current || 0);
    updateGauge(rpmGauge, data.rpm || 0);
}

// Update a gauge chart value
function updateGauge(gauge, value) {
    if (!gauge) {
        console.warn('Attempted to update a non-existent gauge');
        return;
    }
    
    try {
        const update = {
            value: [parseFloat(value)]
        };
        
        // Use Plotly.react for better performance and reliability
        Plotly.react(gauge, update);
    } catch (error) {
        console.error('Error updating gauge:', error);
    }
}

// Update the machine status display
function updateMachineStatus(data) {
    // Get the failure probability from the prediction
    const failureProb = data.failure_probability || 0;
    const probPercent = Math.round(failureProb * 100);
    
    // Update the failure probability display
    failureProbabilityBar.style.width = `${probPercent}%`;
    failureProbabilityText.textContent = probPercent;
    
    // Update status and styling based on probability
    if (failureProb > 0.7) {
        machineStatus.textContent = 'CRITICAL';
        machineStatus.className = 'display-4 mb-3 text-danger';
        failureProbabilityBar.className = 'progress-bar bg-danger';
    } else if (failureProb > 0.4) {
        machineStatus.textContent = 'WARNING';
        machineStatus.className = 'display-4 mb-3 text-warning';
        failureProbabilityBar.className = 'progress-bar bg-warning';
    } else {
        machineStatus.textContent = 'NORMAL';
        machineStatus.className = 'display-4 mb-3 text-success';
        failureProbabilityBar.className = 'progress-bar bg-success';
    }
}

// Update the history chart with historical data
function updateHistoryChart(historyData) {
    if (!historyData || historyData.length === 0) return;
    
    // Convert timestamps to Date objects
    const timestamps = historyData.map(item => new Date(item.timestamp));
    
    // Create traces for each sensor
    const traces = [
        createTrace('Temperature', timestamps, historyData, 'temperature', '°C', '#1f77b4'),
        createTrace('Vibration', timestamps, historyData, 'vibration', 'mm/s²', '#ff7f0e'),
        createTrace('Current', timestamps, historyData, 'current', 'A', '#2ca02c'),
        createTrace('RPM', timestamps, historyData, 'rpm', '', '#d62728')
    ];
    
    const layout = {
        title: 'Sensor Data Over Time',
        xaxis: { title: 'Time' },
        yaxis: { title: 'Value' },
        margin: { t: 30, l: 50, r: 30, b: 50 },
        showlegend: true,
        legend: { orientation: 'h', y: -0.2 },
        height: 300
    };
    
    Plotly.react('sensor-history-chart', traces, layout);
}

// Helper function to create a trace for the history chart
function createTrace(name, timestamps, data, key, unit, color) {
    return {
        x: timestamps,
        y: data.map(item => item[key]),
        name: `${name} (${unit})`,
        type: 'scatter',
        mode: 'lines',
        line: { color: color, width: 2 },
        yaxis: 'y'
    };
}

// Update the alerts display
function updateAlerts(data) {
    // Check for alert conditions
    if (data.temperature > 100) {
        addAlert(`High temperature warning: ${data.temperature}°C`, 'warning');
    }
    
    if (data.vibration > 6) {
        addAlert(`Excessive vibration: ${data.vibration} mm/s²`, 'danger');
    }
    
    if (data.current > 25) {
        addAlert(`High current draw: ${data.current}A`, 'danger');
    }
    
    if (data.state === 'failure') {
        addAlert('Machine failure detected! Immediate maintenance required.', 'danger');
    }
    
    // Update the alert count
    alertCount.textContent = alerts.length;
    alertCount.style.display = alerts.length > 0 ? 'inline-block' : 'none';
    
    // Show/hide the no alerts message
    noAlerts.style.display = alerts.length === 0 ? 'block' : 'none';
}

// Add an alert to the alerts list
function addAlert(message, type = 'info') {
    // Check if this alert already exists
    if (alerts.some(alert => alert.message === message)) {
        return;
    }
    
    const alert = {
        id: Date.now(),
        message: message,
        type: type,
        timestamp: new Date()
    };
    
    alerts.unshift(alert);
    
    // Limit the number of alerts to show
    if (alerts.length > 10) {
        alerts.pop();
    }
    
    // Update the alerts list
    renderAlerts();
    
    // Show a toast notification for critical alerts
    if (type === 'danger') {
        showAlert(message, type);
    }
}

// Render the alerts list
function renderAlerts() {
    alertsList.innerHTML = '';
    
    if (alerts.length === 0) {
        alertsList.appendChild(noAlerts);
        noAlerts.style.display = 'block';
        return;
    }
    
    alerts.forEach(alert => {
        const alertElement = document.createElement('div');
        alertElement.className = `list-group-item list-group-item-${alert.type} d-flex justify-content-between align-items-start`;
        
        const timeString = alert.timestamp.toLocaleTimeString();
        
        alertElement.innerHTML = `
            <div class="ms-2 me-auto">
                <div class="fw-bold">${alert.message}</div>
                <small>${timeString}</small>
            </div>
            <button type="button" class="btn-close" data-alert-id="${alert.id}" aria-label="Dismiss"></button>
        `;
        
        // Add event listener to the close button
        const closeButton = alertElement.querySelector('.btn-close');
        closeButton.addEventListener('click', (e) => {
            e.stopPropagation();
            removeAlert(alert.id);
        });
        
        alertsList.appendChild(alertElement);
    });
}

// Remove an alert by ID
function removeAlert(alertId) {
    alerts = alerts.filter(alert => alert.id !== alertId);
    renderAlerts();
}

// Show a temporary alert/toast
function showAlert(message, type = 'info') {
    const toastContainer = document.createElement('div');
    toastContainer.className = 'position-fixed bottom-0 end-0 p-3';
    toastContainer.style.zIndex = '11';
    
    const toastId = `toast-${Date.now()}`;
    
    toastContainer.innerHTML = `
        <div id="${toastId}" class="toast show" role="alert" aria-live="assertive" aria-atomic="true">
            <div class="toast-header bg-${type} text-white">
                <strong class="me-auto">Alert</strong>
                <button type="button" class="btn-close btn-close-white" data-bs-dismiss="toast" aria-label="Close"></button>
            </div>
            <div class="toast-body">
                ${message}
            </div>
        </div>
    `;
    
    document.body.appendChild(toastContainer);
    
    // Auto-remove the toast after 5 seconds
    setTimeout(() => {
        const toastElement = document.getElementById(toastId);
        if (toastElement) {
            toastElement.classList.remove('show');
            toastElement.classList.add('hide');
            
            // Remove from DOM after animation
            setTimeout(() => {
                if (toastContainer.parentNode) {
                    toastContainer.parentNode.removeChild(toastContainer);
                }
            }, 300);
        }
    }, 5000);
}

// Update the last updated timestamp
function updateLastUpdated() {
    const now = new Date();
    const timeString = now.toLocaleTimeString();
    lastUpdated.textContent = `Last updated: ${timeString}`;
}

// Initialize tooltips
function initTooltips() {
    const tooltipTriggerList = [].slice.call(document.querySelectorAll('[data-bs-toggle="tooltip"]'));
    tooltipTriggerList.map(function (tooltipTriggerEl) {
        return new bootstrap.Tooltip(tooltipTriggerEl);
    });
}

// Initialize popovers
function initPopovers() {
    const popoverTriggerList = [].slice.call(document.querySelectorAll('[data-bs-toggle="popover"]'));
    popoverTriggerList.map(function (popoverTriggerEl) {
        return new bootstrap.Popover(popoverTriggerEl);
    });
}
