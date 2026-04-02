// API Base URL
const API_URL = 'http://localhost:5000/api';

// Chart instance
let tempChart = null;
let energyChart = null;

// Store last simulation results
let lastSimulationResult = null;

// Track visualization variables
let trackAnimationFrame = null;
let trackData = null;
let trackLayout = null;
let trackAnimationIndex = 0;

// DOM Elements
const trackSelect = document.getElementById('track-select');
const materialSelect = document.getElementById('material-select');
const lapsInput = document.getElementById('laps-input');
const coolingInput = document.getElementById('cooling-input');
const coolingValue = document.getElementById('cooling-value');
const weatherSelect = document.getElementById('weather-select');
const channelSelect = document.getElementById('channel-select');
const padCompoundSelect = document.getElementById('pad-compound-select');
const driverStyleSelect = document.getElementById('driver-style-select');
const modeLive = document.getElementById('mode-live');
const mode2D = document.getElementById('mode-2d');
const optimizeBtn = document.getElementById('optimize-btn');
const compareBtn = document.getElementById('compare-btn');
const stintBtn = document.getElementById('stint-btn');
const strategyBtn = document.getElementById('strategy-btn');
const maintenanceBtn = document.getElementById('maintenance-btn');
const aiOptimizeBtn = document.getElementById('ai-optimize-btn');
const simulateBtn = document.getElementById('simulate-btn');
const resultsPanel = document.getElementById('results-panel');
const loadingDiv = document.getElementById('loading');

// Update cooling value display
coolingInput.addEventListener('input', (e) => {
    coolingValue.textContent = parseFloat(e.target.value).toFixed(1);
});

// Simulate button click
simulateBtn.addEventListener('click', runSimulation);

// Optimize button click
optimizeBtn.addEventListener('click', runOptimization);

// Compare button click
compareBtn.addEventListener('click', runComparison);

// Stint button click
stintBtn.addEventListener('click', runStintAnalysis);

// Strategy button click
strategyBtn.addEventListener('click', runStrategyAnalysis);

// Maintenance button click
maintenanceBtn.addEventListener('click', runMaintenanceAnalysis);

// AI Optimize button click
aiOptimizeBtn.addEventListener('click', runAIOptimization);

async function runSimulation() {
    // Get parameters
    const params = {
        track: trackSelect.value,
        material: materialSelect.value,
        laps: parseInt(lapsInput.value),
        cooling: parseFloat(coolingInput.value),
        weather: weatherSelect.value,
        channels: channelSelect.value,
        pad_compound: padCompoundSelect.value,
        driver_style: driverStyleSelect.value
    };
    // DEBUG
    console.log('Sending to API:', params);

    // Show loading
    loadingDiv.style.display = 'block';
    resultsPanel.style.display = 'none';
    simulateBtn.disabled = true;

    // Progress animation
    const progressBar = document.getElementById('progress-bar');
    const statusText = document.getElementById('loading-status');
    const detailsText = document.getElementById('loading-details');
    
    progressBar.style.width = '0%';
    statusText.textContent = 'Initializing simulation...';
    detailsText.textContent = '';

    try {
        // Simulate progress during API call
        let progress = 0;
        const progressInterval = setInterval(() => {
            progress += Math.random() * 15;
            if (progress > 90) progress = 90;
            progressBar.style.width = `${progress}%`;
            
            const statuses = [
                'Computing heat transfer...',
                'Calculating convection...',
                'Processing brake zones...',
                'Analyzing thermal distribution...',
                'Simulating lap conditions...'
            ];
            statusText.textContent = statuses[Math.floor(Math.random() * statuses.length)];
        }, 500);

        // Call API
        const apiEndpoint = mode2D.checked ? '/simulate_2d' : '/simulate';
        const response = await fetch(`${API_URL}${apiEndpoint}`, {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json'
            },
            body: JSON.stringify(params)
        });

        const result = await response.json();

        clearInterval(progressInterval);
        progressBar.style.width = '100%';
        statusText.textContent = 'Simulation complete!';

        if (result.success) {
            await new Promise(resolve => setTimeout(resolve, 500));
            displayResults(result);
        } else {
            alert('Simulation failed!');
        }
    } catch (error) {
        console.error('Error:', error);
        alert('Failed to connect to API. Make sure the backend is running!');
    } finally {
        loadingDiv.style.display = 'none';
        simulateBtn.disabled = false;
    }
}

function displayResults(result) {
    console.log('API Response:', result);
    
    // Store for maintenance analysis
    lastSimulationResult = result;
    
    // DEBUG: Check if element exists
    const peakTempEl = document.getElementById('peak-temp');
    console.log('peak-temp element:', peakTempEl);
    
    // Check if live telemetry mode
    if (modeLive && modeLive.checked && result.data) {
        displayLiveTelemetry(result);
        return;
    }
    
    // Check if 2D mode
    const is2D = result.hotspot_data !== undefined;
    
    document.getElementById('peak-temp').textContent = `${result.peak_temp.toFixed(1)}°C`;
    document.getElementById('material-limit').textContent = `${result.material_limit.toFixed(1)}°C`;
    
    const statusEl = document.getElementById('status');
    if (result.within_limits) {
        statusEl.textContent = '✅ SAFE';
        statusEl.className = 'stat-value status-safe';
    } else {
        const overshoot = result.peak_temp - result.material_limit;
        statusEl.textContent = `⚠️ +${overshoot.toFixed(1)}°C`;
        statusEl.className = 'stat-value status-danger';
    }

    // Brake fade (only in 1D mode)
    if (result.data && result.data.fade) {
        const minFade = Math.min(...result.data.fade);
        const fadeEl = document.getElementById('brake-fade');
        fadeEl.textContent = `${minFade.toFixed(1)}%`;
        if (minFade > 90) {
            fadeEl.className = 'stat-value status-safe';
        } else if (minFade > 75) {
            fadeEl.className = 'stat-value status-warning';
        } else {
            fadeEl.className = 'stat-value status-danger';
        }
    } else {
        document.getElementById('brake-fade').textContent = '--';
    }

    // Energy balance (only in 1D mode)
    if (result.data && result.data.energy_input) {
        const finalEnergyIn = result.data.energy_input[result.data.energy_input.length - 1];
        const finalEnergyStored = result.data.energy_stored[result.data.energy_stored.length - 1];
        const energyEfficiency = (finalEnergyStored / finalEnergyIn) * 100;
        const energyEl = document.getElementById('energy-balance');
        energyEl.textContent = `${energyEfficiency.toFixed(1)}%`;
        energyEl.className = 'stat-value';
    } else {
        document.getElementById('energy-balance').textContent = '--';
    }

    // Warping risk (only in 1D mode)
    if (result.data && result.data.warping_risk) {
        const maxRisk = Math.max(...result.data.warping_risk);
        const warpEl = document.getElementById('warping-risk');
        warpEl.textContent = `${maxRisk.toFixed(1)}%`;
        if (maxRisk < 30) {
            warpEl.className = 'stat-value status-safe';
        } else if (maxRisk < 60) {
            warpEl.className = 'stat-value status-warning';
        } else {
            warpEl.className = 'stat-value status-danger';
        }
    } else {
        document.getElementById('warping-risk').textContent = '--';
    }

    // Thermal stress analysis (only in 1D mode)
    if (result.stress_analysis) {
        const stress = result.stress_analysis;
        
        // Von Mises stress
        const vonMisesEl = document.getElementById('von-mises-stress');
        vonMisesEl.textContent = `${stress.max_stress.toFixed(1)} MPa`;
        
        // Safety factor
        const safetyEl = document.getElementById('safety-factor');
        safetyEl.textContent = stress.final.safety_factor.toFixed(2);
        if (stress.final.safety_factor > 2.0) {
            safetyEl.className = 'stat-value status-safe';
        } else if (stress.final.safety_factor > 1.2) {
            safetyEl.className = 'stat-value status-warning';
        } else {
            safetyEl.className = 'stat-value status-danger';
        }
        
        // Crack risk
        const crackEl = document.getElementById('crack-risk');
        crackEl.textContent = `${stress.risk_level} (${stress.final.crack_risk_percent.toFixed(1)}%)`;
        if (stress.risk_level === 'LOW') {
            crackEl.className = 'stat-value status-safe';
        } else if (stress.risk_level === 'MEDIUM') {
            crackEl.className = 'stat-value status-warning';
        } else {
            crackEl.className = 'stat-value status-danger';
        }
    } else {
        document.getElementById('von-mises-stress').textContent = '--';
        document.getElementById('safety-factor').textContent = '--';
        document.getElementById('crack-risk').textContent = '--';
    }

    // Pad wear analysis (only in 1D mode)
    if (result.pad_wear) {
        const padWear = result.pad_wear;
        
        // Pad thickness
        const thicknessEl = document.getElementById('pad-thickness');
        thicknessEl.textContent = `${padWear.current_thickness_mm.toFixed(2)} mm`;
        
        // Life remaining
        const lifeEl = document.getElementById('pad-life');
        lifeEl.textContent = `${padWear.life_remaining_percent.toFixed(1)}%`;
        if (padWear.life_remaining_percent > 60) {
            lifeEl.className = 'stat-value status-safe';
        } else if (padWear.life_remaining_percent > 30) {
            lifeEl.className = 'stat-value status-warning';
        } else {
            lifeEl.className = 'stat-value status-danger';
        }
        
        // Pad status
        const statusEl = document.getElementById('pad-status');
        statusEl.textContent = padWear.status;
        if (padWear.status === 'GOOD') {
            statusEl.className = 'stat-value status-safe';
        } else if (padWear.status === 'MEDIUM' || padWear.status === 'LOW') {
            statusEl.className = 'stat-value status-warning';
        } else {
            statusEl.className = 'stat-value status-danger';
        }
        // Show wear animation panel
        setupWearAnimation(result.pad_wear);

        // Show advanced charts (only in 1D mode)
        if (!is2D) {
            setupAdvancedCharts(result);
        }
        
    } else {
        document.getElementById('pad-thickness').textContent = '--';
        document.getElementById('pad-life').textContent = '--';
        document.getElementById('pad-status').textContent = '--';
        
        
    }
    

    // Brake balance analysis (only in 1D mode)
    if (result.brake_balance) {
        const balance = result.brake_balance;
        
        // Front brake percentage
        const frontEl = document.getElementById('front-brake');
        frontEl.textContent = `${balance.front_percent.toFixed(1)}%`;
        frontEl.className = 'stat-value';
        
        // Rear brake percentage
        const rearEl = document.getElementById('rear-brake');
        rearEl.textContent = `${balance.rear_percent.toFixed(1)}%`;
        rearEl.className = 'stat-value';
        
        // Balance bias
        const biasEl = document.getElementById('balance-bias');
        biasEl.textContent = balance.bias;
        if (balance.bias === 'Balanced') {
            biasEl.className = 'stat-value status-safe';
        } else {
            biasEl.className = 'stat-value status-warning';
        }
        
        // Recommendation
        const recEl = document.getElementById('balance-recommendation');
        recEl.querySelector('p').textContent = balance.recommendation;
    } else {
        document.getElementById('front-brake').textContent = '--';
        document.getElementById('rear-brake').textContent = '--';
        document.getElementById('balance-bias').textContent = '--';
        document.getElementById('balance-recommendation').querySelector('p').textContent = '--';
    }

    // Glazing risk analysis (only in 1D mode)
    if (result.glazing_risk) {
        const glazing = result.glazing_risk;
        
        // Glazing risk percentage
        const riskEl = document.getElementById('glazing-risk-value');
        riskEl.textContent = `${glazing.glazing_risk_percent.toFixed(1)}%`;
        if (glazing.glazing_risk_percent < 40) {
            riskEl.className = 'stat-value status-safe';
        } else if (glazing.glazing_risk_percent < 70) {
            riskEl.className = 'stat-value status-warning';
        } else {
            riskEl.className = 'stat-value status-danger';
        }
        
        // Risk level
        const levelEl = document.getElementById('glazing-level');
        levelEl.textContent = glazing.risk_level;
        if (glazing.risk_level === 'NONE' || glazing.risk_level === 'LOW') {
            levelEl.className = 'stat-value status-safe';
        } else if (glazing.risk_level === 'MODERATE' || glazing.risk_level === 'HIGH') {
            levelEl.className = 'stat-value status-warning';
        } else {
            levelEl.className = 'stat-value status-danger';
        }
        
        // Time above critical
        const timeEl = document.getElementById('glazing-time');
        timeEl.textContent = `${glazing.time_above_critical.toFixed(1)}s`;
        timeEl.className = 'stat-value';
        
        // Recommendation
        const recEl = document.getElementById('glazing-recommendation');
        recEl.querySelector('p').textContent = glazing.recommendation;
    } else {
        document.getElementById('glazing-risk-value').textContent = '--';
        document.getElementById('glazing-level').textContent = '--';
        document.getElementById('glazing-time').textContent = '--';
        document.getElementById('glazing-recommendation').querySelector('p').textContent = '--';
    }

    // Compound analysis (only in 1D mode)
    if (result.compound_analysis) {
        const analysis = result.compound_analysis;
        const current = analysis.current;
        const comparison = analysis.comparison;
        
        // Current compound name
        document.getElementById('current-compound-name').textContent = `Current: ${current.compound}`;
        
        // Bar charts
        document.getElementById('compound-grip-bar').style.width = `${current.grip_level * 10}%`;
        document.getElementById('compound-grip-value').textContent = current.grip_level;
        
        document.getElementById('compound-durability-bar').style.width = `${current.durability * 10}%`;
        document.getElementById('compound-durability-value').textContent = current.durability;
        
        document.getElementById('compound-temp-bar').style.width = `${current.temp_tolerance * 10}%`;
        document.getElementById('compound-temp-value').textContent = current.temp_tolerance;
        
        // Pros
        const prosEl = document.getElementById('compound-pros');
        prosEl.innerHTML = '<h5 style="color: #00ff00; margin-bottom: 10px;">Advantages</h5><ul>' + 
            current.pros.map(p => `<li>${p}</li>`).join('') + '</ul>';
        
        // Cons
        const consEl = document.getElementById('compound-cons');
        consEl.innerHTML = '<h5 style="color: #ff8800; margin-bottom: 10px;">Trade-offs</h5><ul>' + 
            current.cons.map(c => `<li>${c}</li>`).join('') + '</ul>';
        
        // Recommendation
        const recText = `Recommended: ${comparison.recommended.toUpperCase()} compound. ${comparison.recommendation_reason}`;
        document.getElementById('compound-rec-text').textContent = recText;
    } else {
        document.getElementById('current-compound-name').textContent = 'Current Compound';
        document.getElementById('compound-grip-bar').style.width = '0%';
        document.getElementById('compound-durability-bar').style.width = '0%';
        document.getElementById('compound-temp-bar').style.width = '0%';
        document.getElementById('compound-pros').innerHTML = '';
        document.getElementById('compound-cons').innerHTML = '';
        document.getElementById('compound-rec-text').textContent = '--';
    }

    // Tire temperature correlation (only in 1D mode)
    if (result.tire_temp) {
        const tire = result.tire_temp;
        
        // Tire temperature
        const tempEl = document.getElementById('tire-temp-value');
        tempEl.textContent = `${tire.current_temp.toFixed(1)}°C`;
        
        // Tire status
        const statusEl = document.getElementById('tire-status');
        statusEl.textContent = tire.status;
        if (tire.status === 'OPTIMAL') {
            statusEl.className = 'stat-value status-safe';
        } else if (tire.status === 'WARM' || tire.status === 'COLD') {
            statusEl.className = 'stat-value status-warning';
        } else {
            statusEl.className = 'stat-value status-danger';
        }
        
        // Grip level
        const gripEl = document.getElementById('tire-grip');
        gripEl.textContent = `${tire.grip_percent.toFixed(1)}%`;
        if (tire.grip_percent > 95) {
            gripEl.className = 'stat-value status-safe';
        } else if (tire.grip_percent > 85) {
            gripEl.className = 'stat-value status-warning';
        } else {
            gripEl.className = 'stat-value status-danger';
        }
        
        // Optimal range and note
        document.getElementById('tire-optimal-range').textContent = tire.optimal_range;
        document.getElementById('tire-note').textContent = tire.note;
    } else {
        document.getElementById('tire-temp-value').textContent = '--';
        document.getElementById('tire-status').textContent = '--';
        document.getElementById('tire-grip').textContent = '--';
        document.getElementById('tire-optimal-range').textContent = '--';
        document.getElementById('tire-note').textContent = '--';
    }

    // Driver analysis (only in 1D mode)
    if (result.driver_analysis) {
        console.log('Driver analysis found:', result.driver_analysis);
        const analysis = result.driver_analysis;
        
        // Current style
        document.getElementById('current-driver-style').textContent = 
            `Current Style: ${analysis.style.toUpperCase()}`;
        
        // Comparison
        const comparison = analysis.comparison;
        
        // Aggressive
        const aggChars = comparison.aggressive.characteristics;
        document.getElementById('aggressive-chars').innerHTML = 
            aggChars.map(c => `<li>${c}</li>`).join('');
        
        // Smooth
        const smoothChars = comparison.smooth.characteristics;
        document.getElementById('smooth-chars').innerHTML = 
            smoothChars.map(c => `<li>${c}</li>`).join('');
        
        // Conservative
        const consChars = comparison.conservative.characteristics;
        document.getElementById('conservative-chars').innerHTML = 
            consChars.map(c => `<li>${c}</li>`).join('');
        
        // Highlight current style
        document.getElementById('driver-aggressive').style.borderColor = 
            analysis.style === 'aggressive' ? '#ffcc00' : '#444';
        document.getElementById('driver-smooth').style.borderColor = 
            analysis.style === 'smooth' ? '#ffcc00' : '#444';
        document.getElementById('driver-conservative').style.borderColor = 
            analysis.style === 'conservative' ? '#ffcc00' : '#444';
    }

    // Track visualization (only in 1D mode)
    if (result.track_layout && result.data) {
        drawTrackLayout(result.track_layout, result.data);
    }

    resultsPanel.style.display = 'block';

    if (!is2D) {
        displayLapBreakdown(result.lap_breakdown, result.material_limit);
        displayBrakeZones(result.brake_zones, result.track_name);
        drawChart(result.data);
        drawEnergyChart(result.data);
    } else {
        // 2D specific visualizations
        drawHotspotChart(result.hotspot_data);
        setupHeatmap(result.heatmap);
    }
    
    // Draw 2D disc visualization
    draw2DDisc(result.peak_temp, result.material_limit);
    
    // Show 3D disc panel
    const disc3DPanel = document.getElementById('disc-3d-panel');
    if (disc3DPanel) {
        disc3DPanel.style.display = 'block';
    }
    
    init3DDisc();
    updateDiscTemperature(result.peak_temp, result.material_limit);
}

function drawChart(data) {
    const ctx = document.getElementById('temp-chart').getContext('2d');

    if (tempChart) {
        tempChart.destroy();
    }

    tempChart = new Chart(ctx, {
        type: 'line',
        data: {
            labels: data.time,
            datasets: [
                {
                    label: 'Peak Temperature',
                    data: data.temp_max,
                    borderColor: '#e10600',
                    backgroundColor: 'rgba(225, 6, 0, 0.1)',
                    borderWidth: 3,
                    fill: true,
                    tension: 0.4
                },
                {
                    label: 'Average Temperature',
                    data: data.temp_avg,
                    borderColor: '#ff8800',
                    backgroundColor: 'rgba(255, 136, 0, 0.1)',
                    borderWidth: 2,
                    fill: true,
                    tension: 0.4
                },
                {
                    label: 'Brake Power (kW)',
                    data: data.power,
                    borderColor: '#0088ff',
                    backgroundColor: 'rgba(0, 136, 255, 0.1)',
                    borderWidth: 2,
                    fill: true,
                    yAxisID: 'y2',
                    tension: 0
                },
                {
                    label: 'Brake Efficiency (%)',
                    data: data.fade,
                    borderColor: '#00ff00',
                    backgroundColor: 'rgba(0, 255, 0, 0.1)',
                    borderWidth: 2,
                    fill: false,
                    yAxisID: 'y3',
                    tension: 0.4
                },
                {
                    label: 'Warping Risk (%)',
                    data: data.warping_risk,
                    borderColor: '#ff00ff',
                    backgroundColor: 'rgba(255, 0, 255, 0.1)',
                    borderWidth: 2,
                    fill: false,
                    yAxisID: 'y3',
                    tension: 0.4
                }
            ]
        },
        options: {
            responsive: true,
            maintainAspectRatio: false,
            interaction: {
                mode: 'index',
                intersect: false
            },
            plugins: {
                title: {
                    display: true,
                    text: 'F1 Brake Disc Temperature vs Time',
                    font: { size: 18, weight: 'bold' }
                },
                legend: {
                    display: true,
                    position: 'top'
                }
            },
            scales: {
                x: {
                    title: {
                        display: true,
                        text: 'Time (seconds)',
                        font: { size: 14, weight: 'bold' }
                    },
                    ticks: {
                        maxTicksLimit: 20
                    }
                },
                y: {
                    title: {
                        display: true,
                        text: 'Temperature (°C)',
                        font: { size: 14, weight: 'bold' }
                    },
                    beginAtZero: false
                },
                y2: {
                    position: 'right',
                    title: {
                        display: true,
                        text: 'Brake Power (kW)',
                        font: { size: 14, weight: 'bold' }
                    },
                    grid: {
                        drawOnChartArea: false
                    }
                },
                y3: {
                    position: 'right',
                    title: {
                        display: true,
                        text: 'Efficiency (%)',
                        font: { size: 12, weight: 'bold' }
                    },
                    min: 0,
                    max: 100,
                    grid: {
                        drawOnChartArea: false
                    }
                }
            }
        }
    });
}

function drawEnergyChart(data) {
    const ctx = document.getElementById('energy-chart').getContext('2d');

    // Destroy old chart if exists
    if (energyChart) {
        energyChart.destroy();
    }

    energyChart = new Chart(ctx, {
        type: 'line',
        data: {
            labels: data.time,
            datasets: [
                {
                    label: 'Energy Input (kJ)',
                    data: data.energy_input,
                    borderColor: '#ff0000',
                    backgroundColor: 'rgba(255, 0, 0, 0.1)',
                    borderWidth: 3,
                    fill: true,
                    tension: 0.4
                },
                {
                    label: 'Energy Stored in Disc (kJ)',
                    data: data.energy_stored,
                    borderColor: '#00ff00',
                    backgroundColor: 'rgba(0, 255, 0, 0.1)',
                    borderWidth: 3,
                    fill: true,
                    tension: 0.4
                }
            ]
        },
        options: {
            responsive: true,
            maintainAspectRatio: false,
            plugins: {
                title: {
                    display: true,
                    text: 'Energy Balance: Input vs Stored',
                    font: { size: 18, weight: 'bold' }
                }
            },
            scales: {
                x: {
                    title: {
                        display: true,
                        text: 'Time (seconds)',
                        font: { size: 14, weight: 'bold' }
                    }
                },
                y: {
                    title: {
                        display: true,
                        text: 'Energy (kJ)',
                        font: { size: 14, weight: 'bold' }
                    }
                }
            }
        }
    });
}

function displayBrakeZones(zones, trackName) {
    const grid = document.getElementById('brake-zones-grid');
    grid.innerHTML = '';
    
    zones.forEach((zone, index) => {
        const card = document.createElement('div');
        card.className = 'brake-zone-card';
        card.innerHTML = `
            <h4>${index + 1}. ${zone.name}</h4>
            <p><strong>Duration:</strong> ${zone.duration.toFixed(1)}s</p>
            <p><strong>Power:</strong> ${zone.power.toFixed(0)} kW</p>
            <p><strong>Entry Speed:</strong> ${zone.entry_speed} m/s</p>
        `;
        grid.appendChild(card);
    });
}

function displayLapBreakdown(laps, materialLimit) {
    const grid = document.getElementById('lap-breakdown-grid');
    grid.innerHTML = '';
    
    laps.forEach((lap) => {
        const card = document.createElement('div');
        card.className = 'lap-card';
        
        let tempColor = '#00ff00';
        if (lap.max_temp > materialLimit * 0.9) {
            tempColor = '#ff0000';
        } else if (lap.max_temp > materialLimit * 0.75) {
            tempColor = '#ffaa00';
        }
        
        card.innerHTML = `
            <div class="lap-number">Lap ${lap.lap}</div>
            <div class="lap-temp" style="color: ${tempColor};">${lap.max_temp.toFixed(1)}°C</div>
            <div class="lap-label">Peak Temp</div>
            <div class="lap-temp">${lap.avg_temp.toFixed(1)}°C</div>
            <div class="lap-label">Average</div>
        `;
        grid.appendChild(card);
    });
}

let discScene, discCamera, discRenderer, discMesh;
let isDiscAnimating = false;

function init3DDisc() {
    const canvas = document.getElementById('disc-3d');
    const width = canvas.clientWidth;
    const height = canvas.clientHeight;

    discScene = new THREE.Scene();
    discScene.background = new THREE.Color(0x000000);

    discCamera = new THREE.PerspectiveCamera(45, width / height, 0.1, 1000);
    discCamera.position.set(0, 0, 3);
    discCamera.lookAt(0, 0, 0);

    discRenderer = new THREE.WebGLRenderer({ canvas: canvas, antialias: true });
    discRenderer.setSize(width, height);

    const discGroup = new THREE.Group();

    const geometry = new THREE.TorusGeometry(1.2, 0.5, 32, 100);
    const material = new THREE.MeshStandardMaterial({ 
        color: 0xff0000,
        emissive: 0xff0000,
        emissiveIntensity: 0.5,
        metalness: 0.8,
        roughness: 0.2
    });
    const mainDisc = new THREE.Mesh(geometry, material);
    discGroup.add(mainDisc);

    for (let i = 0; i < 8; i++) {
        const angle = (i / 8) * Math.PI * 2;
        const spokeGeometry = new THREE.BoxGeometry(0.08, 2.5, 0.08);
        const spokeMaterial = new THREE.MeshBasicMaterial({ color: 0x000000 });
        const spoke = new THREE.Mesh(spokeGeometry, spokeMaterial);
        spoke.position.set(0, 0, 0);
        spoke.rotation.z = angle;
        discGroup.add(spoke);
    }

    discScene.add(discGroup);
    discMesh = discGroup;

    const light = new THREE.PointLight(0xffffff, 1.5, 100);
    light.position.set(5, 5, 5);
    discScene.add(light);

    const ambientLight = new THREE.AmbientLight(0x606060);
    discScene.add(ambientLight);

    isDiscAnimating = true;
    animate3DDisc();
}

function animate3DDisc() {
    if (!isDiscAnimating) return;

    requestAnimationFrame(animate3DDisc);

    if (discMesh) {
        discMesh.rotation.z += 0.02;
    }

    discRenderer.render(discScene, discCamera);
}

function updateDiscTemperature(temp, maxTemp) {
    if (!discMesh) return;
    
    const actualDisc = discMesh.children[0];
    if (!actualDisc || !actualDisc.material) return;

    let color;
    const ratio = temp / maxTemp;

    if (ratio < 0.3) {
        color = new THREE.Color(0x0088ff).lerp(new THREE.Color(0x00ffff), ratio / 0.3);
    } else if (ratio < 0.5) {
        color = new THREE.Color(0x00ffff).lerp(new THREE.Color(0x00ff00), (ratio - 0.3) / 0.2);
    } else if (ratio < 0.7) {
        color = new THREE.Color(0x00ff00).lerp(new THREE.Color(0xffff00), (ratio - 0.5) / 0.2);
    } else if (ratio < 0.9) {
        color = new THREE.Color(0xffff00).lerp(new THREE.Color(0xff8800), (ratio - 0.7) / 0.2);
    } else {
        color = new THREE.Color(0xff8800).lerp(new THREE.Color(0xff0000), (ratio - 0.9) / 0.1);
    }

    actualDisc.material.color = color;
    actualDisc.material.emissive = color;
    actualDisc.material.emissiveIntensity = ratio * 0.5;

    document.getElementById('disc-temp-display').textContent = `${temp.toFixed(1)}°C`;
    
    const rpm = Math.floor(300 + ratio * 200);
    document.getElementById('disc-rpm-display').textContent = rpm;
}

function stop3DDisc() {
    isDiscAnimating = false;
}
// Live Telemetry System
let telemetryInterval = null;
let telemetryData = null;
let telemetryIndex = 0;
let telemetrySpeed = 5;
let isPaused = false;

function displayLiveTelemetry(result) {
    // Hide normal results, show live panel
    resultsPanel.style.display = 'none';
    const livePanel = document.getElementById('live-telemetry-panel');
    livePanel.style.display = 'block';
    
    // Store data
    telemetryData = result;
    telemetryIndex = 0;
    isPaused = false;
    
    // Setup controls
    document.getElementById('telemetry-play').addEventListener('click', playTelemetry);
    document.getElementById('telemetry-pause').addEventListener('click', pauseTelemetry);
    document.getElementById('telemetry-stop').addEventListener('click', stopTelemetry);
    document.getElementById('telemetry-speed').addEventListener('input', (e) => {
        telemetrySpeed = parseInt(e.target.value);
        document.getElementById('telemetry-speed-label').textContent = `Speed: ${telemetrySpeed}x`;
    });
    
    // Auto-start
    playTelemetry();
}

function playTelemetry() {
    if (telemetryInterval) clearInterval(telemetryInterval);
    isPaused = false;
    
    telemetryInterval = setInterval(() => {
        if (isPaused) return;
        
        updateTelemetryFrame();
        
        telemetryIndex++;
        if (telemetryIndex >= telemetryData.data.time.length) {
            telemetryIndex = 0; // Loop
        }
    }, 1000 / telemetrySpeed); // Update based on speed
}

function pauseTelemetry() {
    isPaused = !isPaused;
    const btn = document.getElementById('telemetry-pause');
    btn.textContent = isPaused ? '▶️ RESUME' : '⏸️ PAUSE';
}

function stopTelemetry() {
    if (telemetryInterval) {
        clearInterval(telemetryInterval);
        telemetryInterval = null;
    }
    telemetryIndex = 0;
    isPaused = false;
    
    // Reset displays
    document.getElementById('live-temp').textContent = '--';
    document.getElementById('live-power').textContent = '--';
    document.getElementById('live-efficiency').textContent = '--';
    document.getElementById('live-pad-temp').textContent = '--';
    document.getElementById('live-lap').textContent = '1';
    document.getElementById('live-time').textContent = '00:00.0';
    document.getElementById('live-status').textContent = 'STOPPED';
}

function updateTelemetryFrame() {
    const idx = telemetryIndex;
    const data = telemetryData.data;
    
    // Update gauges
    const temp = data.temp_max[idx];
    document.getElementById('live-temp').textContent = temp.toFixed(1);
    document.getElementById('live-temp').style.color = temp > 900 ? '#ff0000' : temp > 700 ? '#ff8800' : '#00ff00';
    
    const power = data.power[idx];
    document.getElementById('live-power').textContent = power.toFixed(0);
    document.getElementById('live-power').style.color = power > 500 ? '#ff0000' : power > 200 ? '#ffff00' : '#00ff00';
    
    const efficiency = data.fade[idx];
    document.getElementById('live-efficiency').textContent = efficiency.toFixed(1);
    document.getElementById('live-efficiency').style.color = efficiency > 90 ? '#00ff00' : efficiency > 75 ? '#ffaa00' : '#ff0000';
    
    // Simulated pad temp (slightly lower than disc)
    const padTemp = temp * 0.85;
    document.getElementById('live-pad-temp').textContent = padTemp.toFixed(1);
    
    // Time
    const time = data.time[idx];
    const minutes = Math.floor(time / 60);
    const seconds = (time % 60).toFixed(1);
    document.getElementById('live-time').textContent = `${minutes.toString().padStart(2, '0')}:${seconds.padStart(4, '0')}`;
    
    // Lap (estimate)
    const lapTime = 80; // Approximate
    const currentLap = Math.floor(time / lapTime) + 1;
    document.getElementById('live-lap').textContent = currentLap;
    
    // Status
    const status = power > 0 ? 'BRAKING' : 'RUNNING';
    document.getElementById('live-status').textContent = status;
    document.getElementById('live-status').style.color = power > 0 ? '#ff0000' : '#00ff00';
}


// Comparison System
async function runComparison() {
    // For simplicity: Config A = current settings, Config B = prompt user
    const configA = {
        track: trackSelect.value,
        material: materialSelect.value,
        laps: parseInt(lapsInput.value),
        cooling: parseFloat(coolingInput.value),
        weather: weatherSelect.value,
        channels: channelSelect.value,
        pad_compound: padCompoundSelect.value,
        driver_style: driverStyleSelect.value
    };
    
    // Simple approach: Config B uses different cooling and channels
    const coolingB = prompt('Config B - Cooling Efficiency (5-40):', '30');
    const channelsB = prompt('Config B - Channels (none/basic/advanced/extreme):', 'advanced');
    
    if (!coolingB || !channelsB) {
        alert('Comparison cancelled');
        return;
    }
    
    const configB = {
        ...configA,
        cooling: parseFloat(coolingB),
        channels: channelsB
    };
    
    loadingDiv.style.display = 'block';
    resultsPanel.style.display = 'none';
    compareBtn.disabled = true;
    simulateBtn.disabled = true;
    optimizeBtn.disabled = true;
    
    const progressBar = document.getElementById('progress-bar');
    const statusText = document.getElementById('loading-status');
    
    progressBar.style.width = '0%';
    statusText.textContent = 'Running comparison (2 simulations)...';
    
    try {
        let progress = 0;
        const progressInterval = setInterval(() => {
            progress += Math.random() * 10;
            if (progress > 95) progress = 95;
            progressBar.style.width = `${progress}%`;
        }, 500);
        
        const response = await fetch(`${API_URL}/compare`, {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json'
            },
            body: JSON.stringify({
                config_a: configA,
                config_b: configB
            })
        });
        
        const result = await response.json();
        
        clearInterval(progressInterval);
        progressBar.style.width = '100%';
        statusText.textContent = 'Comparison complete!';
        
        if (result.success) {
            await new Promise(resolve => setTimeout(resolve, 500));
            displayComparison(result);
        } else {
            alert('Comparison failed!');
        }
    } catch (error) {
        console.error('Error:', error);
        alert('Failed to connect to API. Make sure the backend is running!');
    } finally {
        loadingDiv.style.display = 'none';
        compareBtn.disabled = false;
        simulateBtn.disabled = false;
        optimizeBtn.disabled = false;
    }
}

function displayComparison(result) {
    resultsPanel.style.display = 'none';
    const comparisonPanel = document.getElementById('comparison-panel');
    comparisonPanel.style.display = 'block';
    
    const configA = result.config_a;
    const configB = result.config_b;
    const comparison = result.comparison;
    
    // Display Config A results
    document.getElementById('comparison-a-results').innerHTML = `
        <p><strong>Peak Temperature:</strong> ${configA.peak_temp.toFixed(1)}°C</p>
        <p><strong>Material Limit:</strong> ${configA.material_limit}°C</p>
        <p><strong>Status:</strong> ${configA.within_limits ? '✅ SAFE' : '⚠️ OVER LIMIT'}</p>
        <p><strong>Min Efficiency:</strong> ${Math.min(...configA.data.fade).toFixed(1)}%</p>
        <p><strong>Pad Wear:</strong> ${(12 - configA.pad_wear.current_thickness_mm).toFixed(2)}mm</p>
    `;
    
    // Display Config B results
    document.getElementById('comparison-b-results').innerHTML = `
        <p><strong>Peak Temperature:</strong> ${configB.peak_temp.toFixed(1)}°C</p>
        <p><strong>Material Limit:</strong> ${configB.material_limit}°C</p>
        <p><strong>Status:</strong> ${configB.within_limits ? '✅ SAFE' : '⚠️ OVER LIMIT'}</p>
        <p><strong>Min Efficiency:</strong> ${Math.min(...configB.data.fade).toFixed(1)}%</p>
        <p><strong>Pad Wear:</strong> ${(12 - configB.pad_wear.current_thickness_mm).toFixed(2)}mm</p>
    `;
    
    // Display comparison analysis
    const tempWinner = comparison.temperature.winner;
    const perfWinner = comparison.performance.winner;
    const durWinner = comparison.durability.winner;
    const overallWinner = comparison.overall.winner;
    
    document.getElementById('comparison-analysis').innerHTML = `
        <p><strong>🌡️ Temperature:</strong> Config ${tempWinner} is ${Math.abs(comparison.temperature.difference).toFixed(1)}°C cooler</p>
        <p><strong>⚡ Performance:</strong> Config ${perfWinner} has ${Math.abs(comparison.performance.difference).toFixed(1)}% better efficiency</p>
        <p><strong>🔧 Durability:</strong> Config ${durWinner} has ${Math.abs(comparison.durability.difference).toFixed(2)}mm less wear</p>
        <hr style="margin: 20px 0; border-color: #ff6600;">
        <p><strong>🏆 Overall Winner:</strong> <span class="winner-badge">CONFIG ${overallWinner}</span></p>
        <p><strong>📋 Recommendation:</strong> ${comparison.overall.recommendation}</p>
    `;
}

// Advanced Performance Charts
let radarChart = null;
let gaugeChart = null;
let multiAxisChart = null;

function setupAdvancedCharts(result) {
    const chartsPanel = document.getElementById('advanced-charts-panel');
    chartsPanel.style.display = 'block';
    
    // Prepare data
    const peakTemp = result.peak_temp;
    const materialLimit = result.material_limit;
    const padWear = result.pad_wear ? (12 - result.pad_wear.current_thickness_mm) : 0;
    const efficiency = result.data.fade ? Math.min(...result.data.fade) : 100;
    const stress = result.stress_analysis ? result.stress_analysis.max_stress : 0;
    const tireGrip = result.tire_temp ? result.tire_temp.grip_percent : 100;
    
    // 1. Radar Chart - Performance Metrics
    createRadarChart(peakTemp, materialLimit, padWear, efficiency, stress, tireGrip);
    
    // 2. Gauge Chart - Temperature
    createGaugeChart(peakTemp, materialLimit);
    
    // 3. Multi-Axis Chart - Temp + Efficiency over time
    createMultiAxisChart(result.data);
}

function createRadarChart(peakTemp, materialLimit, padWear, efficiency, stress, tireGrip) {
    const ctx = document.getElementById('radar-chart').getContext('2d');
    
    // Destroy previous
    if (radarChart) {
        radarChart.destroy();
    }
    
    // Normalize values to 0-100 scale
    const tempScore = Math.max(0, 100 - (peakTemp / materialLimit * 100));
    const wearScore = Math.max(0, 100 - (padWear / 10 * 100));
    const efficiencyScore = efficiency;
    const stressScore = Math.max(0, 100 - (stress / 100 * 100));
    const gripScore = tireGrip;
    
    radarChart = new Chart(ctx, {
        type: 'radar',
        data: {
            labels: ['Temperature', 'Pad Life', 'Efficiency', 'Stress', 'Tire Grip'],
            datasets: [{
                label: 'Performance Metrics',
                data: [tempScore, wearScore, efficiencyScore, stressScore, gripScore],
                backgroundColor: 'rgba(0, 204, 204, 0.2)',
                borderColor: '#00cccc',
                borderWidth: 3,
                pointBackgroundColor: '#00cccc',
                pointBorderColor: '#fff',
                pointRadius: 5
            }]
        },
        options: {
            responsive: true,
            maintainAspectRatio: true,
            scales: {
                r: {
                    min: 0,
                    max: 100,
                    ticks: {
                        stepSize: 20,
                        color: '#00cccc'
                    },
                    grid: {
                        color: '#333'
                    },
                    pointLabels: {
                        color: '#00cccc',
                        font: {
                            size: 12,
                            weight: 'bold'
                        }
                    }
                }
            },
            plugins: {
                legend: {
                    display: false
                }
            }
        }
    });
}

function createGaugeChart(peakTemp, materialLimit) {
    const ctx = document.getElementById('gauge-chart').getContext('2d');
    
    // Destroy previous
    if (gaugeChart) {
        gaugeChart.destroy();
    }
    
    // Calculate percentage
    const tempPercent = (peakTemp / materialLimit) * 100;
    const remaining = 100 - tempPercent;
    
    // Color based on temp
    let color;
    if (tempPercent < 70) {
        color = '#00ff00';
    } else if (tempPercent < 85) {
        color = '#ffaa00';
    } else if (tempPercent < 95) {
        color = '#ff6600';
    } else {
        color = '#ff0000';
    }
    
    gaugeChart = new Chart(ctx, {
        type: 'doughnut',
        data: {
            datasets: [{
                data: [tempPercent, remaining],
                backgroundColor: [color, '#222'],
                borderWidth: 0,
                circumference: 180,
                rotation: 270
            }]
        },
        options: {
            responsive: true,
            maintainAspectRatio: true,
            plugins: {
                legend: {
                    display: false
                },
                tooltip: {
                    enabled: false
                }
            }
        },
        plugins: [{
            id: 'gaugeText',
            afterDraw: (chart) => {
                const ctx = chart.ctx;
                const centerX = chart.chartArea.left + (chart.chartArea.right - chart.chartArea.left) / 2;
                const centerY = chart.chartArea.top + (chart.chartArea.bottom - chart.chartArea.top) / 2 + 20;
                
                ctx.save();
                ctx.font = 'bold 32px Arial';
                ctx.fillStyle = color;
                ctx.textAlign = 'center';
                ctx.textBaseline = 'middle';
                ctx.fillText(`${peakTemp.toFixed(0)}°C`, centerX, centerY);
                
                ctx.font = 'bold 14px Arial';
                ctx.fillStyle = '#00cccc';
                ctx.fillText(`${tempPercent.toFixed(1)}% of limit`, centerX, centerY + 30);
                ctx.restore();
            }
        }]
    });
}

function createMultiAxisChart(data) {
    const ctx = document.getElementById('multi-axis-chart').getContext('2d');
    
    // Destroy previous
    if (multiAxisChart) {
        multiAxisChart.destroy();
    }
    
    // Sample data (take every 10th point for performance)
    const sampledTime = data.time.filter((_, i) => i % 10 === 0);
    const sampledTemp = data.temp_max.filter((_, i) => i % 10 === 0);
    const sampledFade = data.fade.filter((_, i) => i % 10 === 0);
    
    multiAxisChart = new Chart(ctx, {
        type: 'line',
        data: {
            labels: sampledTime.map(t => t.toFixed(1)),
            datasets: [
                {
                    label: 'Peak Temperature (°C)',
                    data: sampledTemp,
                    borderColor: '#ff0000',
                    backgroundColor: 'rgba(255, 0, 0, 0.1)',
                    borderWidth: 3,
                    yAxisID: 'y1',
                    tension: 0.4,
                    fill: true
                },
                {
                    label: 'Brake Efficiency (%)',
                    data: sampledFade,
                    borderColor: '#00ff00',
                    backgroundColor: 'rgba(0, 255, 0, 0.1)',
                    borderWidth: 3,
                    yAxisID: 'y2',
                    tension: 0.4,
                    fill: true
                }
            ]
        },
        options: {
            responsive: true,
            maintainAspectRatio: true,
            interaction: {
                mode: 'index',
                intersect: false
            },
            plugins: {
                legend: {
                    display: true,
                    labels: {
                        color: '#00cccc',
                        font: {
                            size: 12,
                            weight: 'bold'
                        }
                    }
                }
            },
            scales: {
                x: {
                    title: {
                        display: true,
                        text: 'Time (seconds)',
                        color: '#00cccc',
                        font: {
                            size: 14,
                            weight: 'bold'
                        }
                    },
                    ticks: {
                        color: '#00cccc'
                    },
                    grid: {
                        color: '#333'
                    }
                },
                y1: {
                    type: 'linear',
                    position: 'left',
                    title: {
                        display: true,
                        text: 'Temperature (°C)',
                        color: '#ff0000',
                        font: {
                            size: 14,
                            weight: 'bold'
                        }
                    },
                    ticks: {
                        color: '#ff0000'
                    },
                    grid: {
                        color: '#333'
                    }
                },
                y2: {
                    type: 'linear',
                    position: 'right',
                    title: {
                        display: true,
                        text: 'Efficiency (%)',
                        color: '#00ff00',
                        font: {
                            size: 14,
                            weight: 'bold'
                        }
                    },
                    ticks: {
                        color: '#00ff00'
                    },
                    grid: {
                        drawOnChartArea: false
                    },
                    min: 0,
                    max: 100
                }
            }
        }
    });
}

console.log('F1 Brake Thermal Simulator initialized');

function drawTrackLayout(layout, data) {
    trackLayout = layout;
    trackData = data;
    
    const canvas = document.getElementById('track-canvas');
    const ctx = canvas.getContext('2d');
    
    // Clear canvas
    ctx.fillStyle = '#000';
    ctx.fillRect(0, 0, canvas.width, canvas.height);
    
    // Draw track path
    ctx.beginPath();
    layout.path.forEach((point, index) => {
        const [x, y, type] = point;
        
        if (index === 0) {
            ctx.moveTo(x, y);
        } else {
            ctx.lineTo(x, y);
        }
        
        // Draw brake zones
        if (type === 'brake_zone') {
            ctx.fillStyle = 'rgba(255, 0, 0, 0.3)';
            ctx.fillRect(x - 10, y - 10, 20, 20);
        }
    });
    
    ctx.strokeStyle = '#00ff00';
    ctx.lineWidth = 3;
    ctx.stroke();
    
    // Draw start/finish line
    const startPoint = layout.path[0];
    ctx.fillStyle = '#ffffff';
    ctx.fillRect(startPoint[0] - 5, startPoint[1] - 15, 10, 30);
    ctx.fillStyle = '#fff';
    ctx.font = 'bold 12px Arial';
    ctx.fillText('START', startPoint[0] - 20, startPoint[1] - 20);
    
    // Setup animation button
    document.getElementById('track-animate-btn').onclick = startTrackAnimation;
    document.getElementById('track-stop-btn').onclick = stopTrackAnimation;
}

function startTrackAnimation() {
    if (!trackLayout || !trackData) return;
    
    trackAnimationIndex = 0;
    
    if (trackAnimationFrame) {
        cancelAnimationFrame(trackAnimationFrame);
    }
    
    animateTrack();
}

function stopTrackAnimation() {
    if (trackAnimationFrame) {
        cancelAnimationFrame(trackAnimationFrame);
        trackAnimationFrame = null;
    }
    
    // Redraw static track
    if (trackLayout && trackData) {
        drawTrackLayout(trackLayout, trackData);
    }
}

function animateTrack() {
    const canvas = document.getElementById('track-canvas');
    const ctx = canvas.getContext('2d');
    
    // Redraw track
    drawTrackLayout(trackLayout, trackData);
    
    // Calculate lap progress
    const totalTime = trackData.time[trackData.time.length - 1];
    const currentTime = trackData.time[trackAnimationIndex];
    const lapProgress = (currentTime % 80) / 80;
    
    // Get car position
    const pathIndex = Math.floor(lapProgress * trackLayout.path.length) % trackLayout.path.length;
    const point = trackLayout.path[pathIndex];
    const [x, y, type] = point;
    
    // Draw car
    const isBraking = (type === 'brake_zone');
    ctx.fillStyle = isBraking ? '#ff0000' : '#ffff00';
    ctx.beginPath();
    ctx.arc(x, y, 8, 0, Math.PI * 2);
    ctx.fill();
    
    // Draw temperature indicator
    const temp = trackData.temp_max[trackAnimationIndex];
    const tempColor = temp > 900 ? '#ff0000' : temp > 700 ? '#ff8800' : '#00ff00';
    ctx.strokeStyle = tempColor;
    ctx.lineWidth = 2;
    ctx.beginPath();
    ctx.arc(x, y, 12, 0, Math.PI * 2);
    ctx.stroke();
    
    // Increment index
    trackAnimationIndex += 5;
    
    if (trackAnimationIndex < trackData.time.length) {
        trackAnimationFrame = requestAnimationFrame(animateTrack);
    } else {
        trackAnimationIndex = 0;
        trackAnimationFrame = requestAnimationFrame(animateTrack);
    }
}
// Stint Analysis System
async function runStintAnalysis() {
    const stintLaps = prompt('Number of laps to analyze (10-50):', '20');
    
    if (!stintLaps || parseInt(stintLaps) < 10 || parseInt(stintLaps) > 50) {
        alert('Please enter 10-50 laps');
        return;
    }
    
    const params = {
        track: trackSelect.value,
        material: materialSelect.value,
        laps: parseInt(stintLaps),
        cooling: parseFloat(coolingInput.value),
        weather: weatherSelect.value,
        channels: channelSelect.value,
        pad_compound: padCompoundSelect.value
    };
    
    loadingDiv.style.display = 'block';
    resultsPanel.style.display = 'none';
    stintBtn.disabled = true;
    simulateBtn.disabled = true;
    compareBtn.disabled = true;
    optimizeBtn.disabled = true;
    
    const progressBar = document.getElementById('progress-bar');
    const statusText = document.getElementById('loading-status');
    
    progressBar.style.width = '0%';
    statusText.textContent = `Analyzing ${stintLaps}-lap stint...`;
    
    try {
        let progress = 0;
        const progressInterval = setInterval(() => {
            progress += Math.random() * 8;
            if (progress > 95) progress = 95;
            progressBar.style.width = `${progress}%`;
        }, 500);
        
        const response = await fetch(`${API_URL}/stint`, {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json'
            },
            body: JSON.stringify(params)
        });
        
        const result = await response.json();
        
        clearInterval(progressInterval);
        progressBar.style.width = '100%';
        statusText.textContent = 'Stint analysis complete!';
        
        if (result.success) {
            await new Promise(resolve => setTimeout(resolve, 500));
            displayStintAnalysis(result);
        } else {
            alert('Stint analysis failed!');
        }
    } catch (error) {
        console.error('Error:', error);
        alert('Failed to connect to API. Make sure the backend is running!');
    } finally {
        loadingDiv.style.display = 'none';
        stintBtn.disabled = false;
        simulateBtn.disabled = false;
        compareBtn.disabled = false;
        optimizeBtn.disabled = false;
    }
}

function displayStintAnalysis(result) {
    resultsPanel.style.display = 'none';
    const stintPanel = document.getElementById('stint-panel');
    stintPanel.style.display = 'block';
    
    const summary = result.summary;
    const prediction = result.prediction;
    
    // Display summary stats
    document.getElementById('stint-total-laps').textContent = summary.total_laps;
    
    const tempIncrease = document.getElementById('stint-temp-increase');
    tempIncrease.textContent = `+${summary.temp_increase_total.toFixed(1)}°C`;
    tempIncrease.style.color = summary.temp_increase_total > 100 ? '#ff0000' : summary.temp_increase_total > 50 ? '#ff8800' : '#00ff00';
    
    const frictionLoss = document.getElementById('stint-friction-loss');
    frictionLoss.textContent = `${summary.friction_loss_percent.toFixed(1)}%`;
    frictionLoss.style.color = summary.friction_loss_percent > 20 ? '#ff0000' : summary.friction_loss_percent > 10 ? '#ff8800' : '#00ff00';
    
    document.getElementById('stint-max-laps').textContent = prediction.max_safe_laps;
    
    // Recommendation
    document.getElementById('stint-rec-text').textContent = prediction.recommendation;
    
    // Draw degradation chart
    drawStintChart(result.lap_data, result.material_limit);
}

function drawStintChart(lapData, materialLimit) {
    const ctx = document.getElementById('stint-chart').getContext('2d');
    
    const laps = lapData.map(d => d.lap);
    const peakTemps = lapData.map(d => d.peak_temp);
    const discCondition = lapData.map(d => d.disc_condition_percent);
    const frictionMult = lapData.map(d => d.friction_multiplier * 100);
    
    new Chart(ctx, {
        type: 'line',
        data: {
            labels: laps,
            datasets: [
                {
                    label: 'Peak Temperature (°C)',
                    data: peakTemps,
                    borderColor: '#ff0000',
                    backgroundColor: 'rgba(255, 0, 0, 0.1)',
                    borderWidth: 3,
                    fill: true,
                    yAxisID: 'y',
                    tension: 0.4
                },
                {
                    label: 'Disc Condition (%)',
                    data: discCondition,
                    borderColor: '#00ffff',
                    backgroundColor: 'rgba(0, 255, 255, 0.1)',
                    borderWidth: 2,
                    fill: true,
                    yAxisID: 'y2',
                    tension: 0.4
                },
                {
                    label: 'Friction Efficiency (%)',
                    data: frictionMult,
                    borderColor: '#00ff00',
                    backgroundColor: 'rgba(0, 255, 0, 0.1)',
                    borderWidth: 2,
                    fill: true,
                    yAxisID: 'y2',
                    tension: 0.4
                }
            ]
        },
        options: {
            responsive: true,
            maintainAspectRatio: false,
            plugins: {
                title: {
                    display: true,
                    text: 'Stint Degradation Over Laps',
                    font: { size: 18, weight: 'bold' },
                    color: '#9933ff'
                },
                legend: {
                    display: true,
                    position: 'top'
                }
            },
            scales: {
                x: {
                    title: {
                        display: true,
                        text: 'Lap Number',
                        font: { size: 14, weight: 'bold' },
                        color: '#9933ff'
                    },
                    grid: {
                        color: '#333'
                    }
                },
                y: {
                    title: {
                        display: true,
                        text: 'Temperature (°C)',
                        font: { size: 14, weight: 'bold' },
                        color: '#ff0000'
                    },
                    grid: {
                        color: '#333'
                    }
                },
                y2: {
                    position: 'right',
                    title: {
                        display: true,
                        text: 'Condition / Friction (%)',
                        font: { size: 14, weight: 'bold' },
                        color: '#00ffff'
                    },
                    min: 0,
                    max: 100,
                    grid: {
                        drawOnChartArea: false
                    }
                }
            }
        }
    });
}

// Race Strategy System
async function runStrategyAnalysis() {
    const raceLaps = prompt('Race distance in laps (e.g., 50, 70, 90):', '50');
    const tireCompound = prompt('Tire compound (soft/medium/hard):', 'medium');
    
    if (!raceLaps || !tireCompound) {
        alert('Strategy analysis cancelled');
        return;
    }
    
    const params = {
        race_laps: parseInt(raceLaps),
        pad_compound: padCompoundSelect.value,
        tire_compound: tireCompound
    };
    
    loadingDiv.style.display = 'block';
    resultsPanel.style.display = 'none';
    strategyBtn.disabled = true;
    simulateBtn.disabled = true;
    compareBtn.disabled = true;
    optimizeBtn.disabled = true;
    stintBtn.disabled = true;
    
    const progressBar = document.getElementById('progress-bar');
    const statusText = document.getElementById('loading-status');
    
    progressBar.style.width = '0%';
    statusText.textContent = 'Calculating race strategy...';
    
    try {
        let progress = 0;
        const progressInterval = setInterval(() => {
            progress += Math.random() * 15;
            if (progress > 95) progress = 95;
            progressBar.style.width = `${progress}%`;
        }, 300);
        
        const response = await fetch(`${API_URL}/strategy`, {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json'
            },
            body: JSON.stringify(params)
        });
        
        const result = await response.json();
        
        clearInterval(progressInterval);
        progressBar.style.width = '100%';
        statusText.textContent = 'Strategy analysis complete!';
        
        if (result.success) {
            await new Promise(resolve => setTimeout(resolve, 500));
            displayStrategyAnalysis(result);
        } else {
            alert('Strategy analysis failed!');
        }
    } catch (error) {
        console.error('Error:', error);
        alert('Failed to connect to API. Make sure the backend is running!');
    } finally {
        loadingDiv.style.display = 'none';
        strategyBtn.disabled = false;
        simulateBtn.disabled = false;
        compareBtn.disabled = false;
        optimizeBtn.disabled = false;
        stintBtn.disabled = false;
    }
}

function displayStrategyAnalysis(result) {
    resultsPanel.style.display = 'none';
    const strategyPanel = document.getElementById('strategy-panel');
    strategyPanel.style.display = 'block';
    
    const strategy = result.strategy;
    const compatibility = result.compatibility;
    
    // Display summary
    document.getElementById('strategy-race-laps').textContent = `${result.race_laps} laps`;
    document.getElementById('strategy-max-stint').textContent = `${strategy.max_stint_length} laps`;
    
    const limiting = strategy.pad_limited ? 'Brake Pads' : 'Disc Condition';
    document.getElementById('strategy-limiting').textContent = limiting;
    
    const optimal = strategy.optimal_strategy;
    document.getElementById('strategy-optimal').textContent = optimal ? optimal.name : 'N/A';
    
    // Display all strategies
    const optionsDiv = document.getElementById('strategy-options');
    let strategiesHTML = '<h3>📋 Available Strategies</h3>';
    
    strategy.all_strategies.forEach(s => {
        const isOptimal = optimal && s.name === optimal.name;
        const riskColor = s.risk_level === 'LOW' ? '#00ff00' : s.risk_level === 'MEDIUM' ? '#ff8800' : '#ff0000';
        
        strategiesHTML += `
            <div class="strategy-option-card">
                <h4>
                    ${s.name}
                    ${isOptimal ? '<span class="strategy-optimal-badge">RECOMMENDED</span>' : ''}
                </h4>
                <p><strong>Pit Stops:</strong> ${s.n_stops} (Total pit time: ${s.total_pit_time}s)</p>
                <p><strong>Stop on Laps:</strong> ${s.stop_laps.length > 0 ? s.stop_laps.join(', ') : 'None'}</p>
                <p><strong>Stint Lengths:</strong> ${s.stint_lengths.join(', ')} laps</p>
                <p><strong>Risk Level:</strong> <span style="color: ${riskColor}; font-weight: bold;">${s.risk_level}</span></p>
                <p><strong>Details:</strong> ${s.recommendation}</p>
            </div>
        `;
    });
    
    optionsDiv.innerHTML = strategiesHTML;
    
    // Display compatibility
    const compatColor = compatibility.compatibility === 'EXCELLENT' ? '#00ff00' : 
                       compatibility.compatibility === 'GOOD' ? '#ffaa00' : '#ff0000';
    
    document.getElementById('strategy-compat-text').innerHTML = `
        <strong style="color: ${compatColor};">${compatibility.compatibility}</strong><br>
        ${compatibility.recommendation}
    `;
}

// Predictive Maintenance System
async function runMaintenanceAnalysis() {
    // Use data from last simulation if available
    let params;
    
    if (lastSimulationResult && lastSimulationResult.pad_wear) {
        // Use real data from last simulation
        params = {
            pad_thickness: lastSimulationResult.pad_wear.current_thickness_mm,
            wear_rate: 0.03,  // From pad compound
            disc_condition: 95.0,  // Estimate
            thermal_cycles: parseInt(lapsInput.value) * 10,  // Estimate
            glazing_risk: lastSimulationResult.glazing_risk.glazing_risk_percent,
            laps_per_session: 50
        };
    } else {
        // No simulation run yet - use defaults
        alert('Please run a simulation first!');
        return;
    }
    
    loadingDiv.style.display = 'block';
    resultsPanel.style.display = 'none';
    maintenanceBtn.disabled = true;
    simulateBtn.disabled = true;
    compareBtn.disabled = true;
    optimizeBtn.disabled = true;
    stintBtn.disabled = true;
    strategyBtn.disabled = true;
    
    const progressBar = document.getElementById('progress-bar');
    const statusText = document.getElementById('loading-status');
    
    progressBar.style.width = '0%';
    statusText.textContent = 'Analyzing component health...';
    
    try {
        let progress = 0;
        const progressInterval = setInterval(() => {
            progress += Math.random() * 20;
            if (progress > 95) progress = 95;
            progressBar.style.width = `${progress}%`;
        }, 200);
        
        const response = await fetch(`${API_URL}/maintenance`, {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json'
            },
            body: JSON.stringify(params)
        });
        
        const result = await response.json();
        
        clearInterval(progressInterval);
        progressBar.style.width = '100%';
        statusText.textContent = 'Maintenance analysis complete!';
        
        if (result.success) {
            await new Promise(resolve => setTimeout(resolve, 500));
            displayMaintenanceAnalysis(result);
        } else {
            alert('Maintenance analysis failed!');
        }
    } catch (error) {
        console.error('Error:', error);
        alert('Failed to connect to API. Make sure the backend is running!');
    } finally {
        loadingDiv.style.display = 'none';
        maintenanceBtn.disabled = false;
        simulateBtn.disabled = false;
        compareBtn.disabled = false;
        optimizeBtn.disabled = false;
        stintBtn.disabled = false;
        strategyBtn.disabled = false;
    }
}

function displayMaintenanceAnalysis(result) {
    console.log('Maintenance Response:', result);
    
    resultsPanel.style.display = 'none';
    const maintenancePanel = document.getElementById('maintenance-panel');
    maintenancePanel.style.display = 'block';
    
    const health = result.health_report;
    const prediction = result.replacement_prediction;
    
    // Overall status
    const overallBadge = document.getElementById('maintenance-overall-status');
    overallBadge.textContent = health.overall_status;
    overallBadge.className = `status-badge ${health.overall_status}`;
    
    // Status colors
    const statusColors = {
        'HEALTHY': '#00ff00',
        'MONITOR': '#ffaa00',
        'WARNING': '#ff8800',
        'CRITICAL': '#ff0000'
    };
    
    // Pad health - USE textContent ONLY
    const padStatus = document.getElementById('pad-status');
    const padLife = document.getElementById('pad-life');
    const padThickness = document.getElementById('pad-thickness');
    const padAction = document.getElementById('pad-action');
    
    if (padStatus) padStatus.textContent = health.pad.status;
    if (padStatus) padStatus.style.color = statusColors[health.pad.status];
    if (padLife) padLife.textContent = `${health.pad.life_remaining_percent.toFixed(1)}%`;
    if (padThickness) padThickness.textContent = `${health.pad.current_thickness_mm.toFixed(2)} mm`;
    if (padAction) padAction.textContent = health.pad.action;
    
    // Disc health
    const discStatus = document.getElementById('disc-status');
    const discCondition = document.getElementById('disc-condition');
    const discAction = document.getElementById('disc-action');
    
    if (discStatus) discStatus.textContent = health.disc.status;
    if (discStatus) discStatus.style.color = statusColors[health.disc.status];
    if (discCondition) discCondition.textContent = `${health.disc.condition_percent.toFixed(1)}%`;
    if (discAction) discAction.textContent = health.disc.action;
    
    // Glazing health
    const glazingStatus = document.getElementById('glazing-status');
    const glazingLevel = document.getElementById('glazing-level');
    const glazingAction = document.getElementById('glazing-action');
    
    if (glazingStatus) glazingStatus.textContent = health.glazing.status;
    if (glazingStatus) glazingStatus.style.color = statusColors[health.glazing.status];
    if (glazingLevel) glazingLevel.textContent = `${health.glazing.risk_percent.toFixed(1)}%`;
    if (glazingAction) glazingAction.textContent = health.glazing.action;
    
    // Thermal stress
    const thermalStatus = document.getElementById('thermal-status');
    const thermalDamage = document.getElementById('thermal-damage');
    const thermalAction = document.getElementById('thermal-action');
    
    if (thermalStatus) thermalStatus.textContent = health.thermal_stress.status;
    if (thermalStatus) thermalStatus.style.color = statusColors[health.thermal_stress.status];
    if (thermalDamage) thermalDamage.textContent = `${health.thermal_stress.damage_percent.toFixed(1)}%`;
    if (thermalAction) thermalAction.textContent = health.thermal_stress.action;
    
    // Replacement prediction
    document.getElementById('maint-laps-remaining').textContent = `${prediction.laps_remaining} laps`;
    document.getElementById('maint-sessions-remaining').textContent = `${prediction.sessions_remaining} sessions`;
    
    // Milestones
    let milestonesHTML = '';
    prediction.milestones.forEach(m => {
        milestonesHTML += `
            <div class="milestone-item ${m.severity}">
                <p><strong>Lap ${m.laps}:</strong> ${m.message}</p>
            </div>
        `;
    });
    document.getElementById('maint-milestones').innerHTML = milestonesHTML;
}

// AI Optimizer System
async function runAIOptimization() {
    const params = {
        track: trackSelect.value,
        material: materialSelect.value,
        weather: weatherSelect.value,
        laps: parseInt(lapsInput.value)
    };
    
    loadingDiv.style.display = 'block';
    resultsPanel.style.display = 'none';
    aiOptimizeBtn.disabled = true;
    simulateBtn.disabled = true;
    compareBtn.disabled = true;
    optimizeBtn.disabled = true;
    stintBtn.disabled = true;
    strategyBtn.disabled = true;
    maintenanceBtn.disabled = true;
    
    const progressBar = document.getElementById('progress-bar');
    const statusText = document.getElementById('loading-status');
    
    progressBar.style.width = '0%';
    statusText.textContent = 'AI analyzing optimal configuration...';
    
    try {
        let progress = 0;
        const progressInterval = setInterval(() => {
            progress += Math.random() * 15;
            if (progress > 95) progress = 95;
            progressBar.style.width = `${progress}%`;
        }, 250);
        
        const response = await fetch(`${API_URL}/ai-optimize`, {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json'
            },
            body: JSON.stringify(params)
        });
        
        const result = await response.json();
        
        clearInterval(progressInterval);
        progressBar.style.width = '100%';
        statusText.textContent = 'AI optimization complete!';
        
        if (result.success) {
            await new Promise(resolve => setTimeout(resolve, 500));
            displayAIOptimization(result);
        } else {
            alert('AI optimization failed!');
        }
    } catch (error) {
        console.error('Error:', error);
        alert('Failed to connect to API. Make sure the backend is running!');
    } finally {
        loadingDiv.style.display = 'none';
        aiOptimizeBtn.disabled = false;
        simulateBtn.disabled = false;
        compareBtn.disabled = false;
        optimizeBtn.disabled = false;
        stintBtn.disabled = false;
        strategyBtn.disabled = false;
        maintenanceBtn.disabled = false;
    }
}

function displayAIOptimization(result) {
    resultsPanel.style.display = 'none';
    const aiPanel = document.getElementById('ai-optimizer-panel');
    aiPanel.style.display = 'block';
    
    const recommendation = result.recommendation;
    const stats = result.learning_stats;
    
    // Learning stats
    document.getElementById('ai-total-sims').textContent = stats.total_simulations;
    
    const learningStatus = document.getElementById('ai-learning-status');
    learningStatus.textContent = stats.learning_status;
    learningStatus.style.color = stats.learning_status === 'TRAINED' ? '#00ff00' : '#ffaa00';
    
    const confidence = document.getElementById('ai-confidence');
    confidence.textContent = `${recommendation.confidence_percent}%`;
    confidence.style.color = recommendation.confidence_percent > 70 ? '#00ff00' : 
                             recommendation.confidence_percent > 50 ? '#ffaa00' : '#ff8800';
    
    const source = document.getElementById('ai-source');
    source.textContent = recommendation.source;
    source.style.color = recommendation.source === 'LEARNED' ? '#00ff00' : '#9933ff';
    
    // Recommendation
    document.getElementById('ai-rec-cooling').textContent = recommendation.cooling;
    document.getElementById('ai-rec-channels').textContent = recommendation.channels.toUpperCase();
    document.getElementById('ai-rec-compound').textContent = recommendation.pad_compound.toUpperCase();
    document.getElementById('ai-reasoning').textContent = recommendation.reasoning;
    
    // Apply button
    document.getElementById('apply-ai-config').onclick = () => {
        coolingInput.value = recommendation.cooling;
        channelSelect.value = recommendation.channels;
        padCompoundSelect.value = recommendation.pad_compound;
        
        alert('✅ AI configuration applied! Click "Run Simulation" to test it.');
        aiPanel.style.display = 'none';
    };
    
    // Alternatives (if any)
    if (recommendation.alternative_configs && recommendation.alternative_configs.length > 0) {
        document.getElementById('ai-alternatives').style.display = 'block';
        
        let altHTML = '';
        recommendation.alternative_configs.forEach(alt => {
            altHTML += `
                <div class="ai-alt-card">
                    <p><strong>Rank ${alt.rank}:</strong> Score ${alt.score.toFixed(1)}/100</p>
                    <p>Cooling: ${alt.cooling}%, Channels: ${alt.channels}, Compound: ${alt.pad_compound}</p>
                </div>
            `;
        });
        document.getElementById('ai-alt-list').innerHTML = altHTML;
    } else {
        document.getElementById('ai-alternatives').style.display = 'none';
    }
}

// Wear Progress Animation System
let wearAnimationData = null;

function setupWearAnimation(padWearData) {
    wearAnimationData = padWearData;
    
    const wearPanel = document.getElementById('wear-animation-panel');
    wearPanel.style.display = 'block';
    
    // Set current state (after wear)
    updateWearDisplay(padWearData.current_thickness_mm, false);
    
    // Animate button
    document.getElementById('animate-wear-btn').onclick = animateWearProcess;
    document.getElementById('reset-wear-btn').onclick = resetWearAnimation;
}

function updateWearDisplay(currentThickness, animate = true) {
    const maxThickness = 12.0;
    const minThickness = 2.0;
    
    // Calculate percentage
    const heightPercent = ((currentThickness - minThickness) / (maxThickness - minThickness)) * 100;
    
    // Color based on thickness
    let color;
    if (currentThickness > 10) {
        color = '#00ff00'; // Green - excellent
    } else if (currentThickness > 7) {
        color = '#88ff00'; // Yellow-green - good
    } else if (currentThickness > 5) {
        color = '#ffaa00'; // Orange - monitor
    } else if (currentThickness > 3) {
        color = '#ff6600'; // Orange-red - warning
    } else {
        color = '#ff0000'; // Red - critical
    }
    
    const padBar = document.getElementById('pad-current-bar');
    const padLabel = document.getElementById('pad-current-label');
    
    if (animate) {
        padBar.style.transition = 'height 0.5s ease, background 0.5s ease';
    } else {
        padBar.style.transition = 'none';
    }
    
    padBar.style.height = `${heightPercent}%`;
    padBar.style.background = color;
    padLabel.textContent = `${currentThickness.toFixed(2)} mm`;
    
    // Update stats
    const totalWear = maxThickness - currentThickness;
    const lifeRemaining = ((currentThickness - minThickness) / (maxThickness - minThickness)) * 100;
    
    document.getElementById('total-wear').textContent = `${totalWear.toFixed(2)} mm`;
    
    const lifeEl = document.getElementById('life-remaining');
    lifeEl.textContent = `${lifeRemaining.toFixed(1)}%`;
    lifeEl.style.color = lifeRemaining > 70 ? '#00ff00' : lifeRemaining > 40 ? '#ffaa00' : '#ff0000';
    
    const statusEl = document.getElementById('wear-status');
    if (currentThickness > 10) {
        statusEl.textContent = 'EXCELLENT';
        statusEl.style.color = '#00ff00';
    } else if (currentThickness > 7) {
        statusEl.textContent = 'GOOD';
        statusEl.style.color = '#88ff00';
    } else if (currentThickness > 5) {
        statusEl.textContent = 'MONITOR';
        statusEl.style.color = '#ffaa00';
    } else if (currentThickness > 3) {
        statusEl.textContent = 'WARNING';
        statusEl.style.color = '#ff6600';
    } else {
        statusEl.textContent = 'CRITICAL';
        statusEl.style.color = '#ff0000';
    }
}

async function animateWearProcess() {
    if (!wearAnimationData) return;
    
    const startThickness = 12.0;
    const endThickness = wearAnimationData.current_thickness_mm;
    const steps = 20;
    const stepDuration = 100; // ms
    
    document.getElementById('animate-wear-btn').disabled = true;
    
    // Reset to start
    updateWearDisplay(startThickness, false);
    
    await new Promise(resolve => setTimeout(resolve, 500));
    
    // Animate wear
    for (let i = 0; i <= steps; i++) {
        const progress = i / steps;
        const currentThickness = startThickness - (startThickness - endThickness) * progress;
        
        updateWearDisplay(currentThickness, true);
        
        await new Promise(resolve => setTimeout(resolve, stepDuration));
    }
    
    document.getElementById('animate-wear-btn').disabled = false;
}

function resetWearAnimation() {
    if (!wearAnimationData) return;
    
    updateWearDisplay(12.0, false);
    
    setTimeout(() => {
        updateWearDisplay(wearAnimationData.current_thickness_mm, true);
    }, 100);
}

// 2D Temperature Heatmap System
function setupHeatmap(heatmapData) {
    const heatmapPanel = document.getElementById('heatmap-panel');
    heatmapPanel.style.display = 'block';
    
    const canvas = document.getElementById('heatmap-canvas');
    const ctx = canvas.getContext('2d');
    const tooltip = document.getElementById('heatmap-tooltip');
    
    // Data
    const radialPoints = heatmapData.radial; // mm
    const angularPoints = heatmapData.angular; // degrees
    const temperatures = heatmapData.temperatures; // 2D array
    
    // Find min/max temp
    let minTemp = Infinity;
    let maxTemp = -Infinity;
    
    temperatures.forEach(row => {
        row.forEach(temp => {
            if (temp > 0) { // Ignore zero/invalid temps
                minTemp = Math.min(minTemp, temp);
                maxTemp = Math.max(maxTemp, temp);
            }
        });
    });
    
    // Update legend
    document.getElementById('heatmap-min').textContent = `${minTemp.toFixed(0)}°C`;
    document.getElementById('heatmap-max').textContent = `${maxTemp.toFixed(0)}°C`;
    
    // Draw heatmap
    drawHeatmap(ctx, radialPoints, angularPoints, temperatures, minTemp, maxTemp);
    
    // Mouse interaction
    canvas.addEventListener('mousemove', (e) => {
        const rect = canvas.getBoundingClientRect();
        const x = e.clientX - rect.left;
        const y = e.clientY - rect.top;
        
        // Convert to canvas coordinates
        const centerX = canvas.width / 2;
        const centerY = canvas.height / 2;
        
        const dx = x - centerX;
        const dy = y - centerY;
        const radius = Math.sqrt(dx * dx + dy * dy);
        let angle = Math.atan2(dy, dx) * 180 / Math.PI;
        if (angle < 0) angle += 360;
        
        // Convert radius from pixels to mm
        const maxRadiusPx = Math.min(canvas.width, canvas.height) / 2 - 20;
        const maxRadiusMm = Math.max(...radialPoints);
        const radiusMm = (radius / maxRadiusPx) * maxRadiusMm;
        
        // Find nearest data point
        if (radiusMm > 140 && radiusMm < 165) { // Within disc bounds
            const rIndex = findNearestIndex(radialPoints, radiusMm);
            const aIndex = findNearestIndex(angularPoints, angle);
            
            const temp = temperatures[rIndex][aIndex];
            
            if (temp > 0) {
                tooltip.style.display = 'block';
                tooltip.style.left = `${e.clientX - rect.left + 20}px`;
                tooltip.style.top = `${e.clientY - rect.top - 40}px`;
                
                tooltip.querySelector('.tooltip-temp').textContent = `${temp.toFixed(1)}°C`;
                tooltip.querySelector('.tooltip-pos').textContent = 
                    `Radius: ${radiusMm.toFixed(0)}mm, Angle: ${angle.toFixed(0)}°`;
            } else {
                tooltip.style.display = 'none';
            }
        } else {
            tooltip.style.display = 'none';
        }
    });
    
    canvas.addEventListener('mouseleave', () => {
        tooltip.style.display = 'none';
    });
}

function drawHeatmap(ctx, radialPoints, angularPoints, temperatures, minTemp, maxTemp) {
    const width = ctx.canvas.width;
    const height = ctx.canvas.height;
    const centerX = width / 2;
    const centerY = height / 2;
    
    // Clear canvas
    ctx.fillStyle = '#000';
    ctx.fillRect(0, 0, width, height);
    
    // Scale factor (pixels per mm)
    const maxRadiusMm = Math.max(...radialPoints);
    const maxRadiusPx = Math.min(width, height) / 2 - 20;
    const scale = maxRadiusPx / maxRadiusMm;
    
    // Draw temperature cells
    for (let i = 0; i < radialPoints.length - 1; i++) {
        for (let j = 0; j < angularPoints.length; j++) {
            const r1 = radialPoints[i] * scale;
            const r2 = radialPoints[i + 1] * scale;
            const a1 = angularPoints[j] * Math.PI / 180;
            const a2 = angularPoints[(j + 1) % angularPoints.length] * Math.PI / 180;
            
            const temp = temperatures[i][j];
            
            if (temp > 0) {
                const color = getTemperatureColor(temp, minTemp, maxTemp);
                
                ctx.fillStyle = color;
                ctx.beginPath();
                ctx.arc(centerX, centerY, r2, a1, a2);
                ctx.arc(centerX, centerY, r1, a2, a1, true);
                ctx.closePath();
                ctx.fill();
            }
        }
    }
    
    // Draw disc outline
    ctx.strokeStyle = '#fff';
    ctx.lineWidth = 2;
    ctx.beginPath();
    ctx.arc(centerX, centerY, radialPoints[0] * scale, 0, Math.PI * 2);
    ctx.stroke();
    ctx.beginPath();
    ctx.arc(centerX, centerY, radialPoints[radialPoints.length - 1] * scale, 0, Math.PI * 2);
    ctx.stroke();
}

function getTemperatureColor(temp, minTemp, maxTemp) {
    // Normalize temperature to 0-1
    const normalized = (temp - minTemp) / (maxTemp - minTemp);
    
    // Color scale: Blue -> Cyan -> Green -> Yellow -> Orange -> Red
    let r, g, b;
    
    if (normalized < 0.2) {
        // Blue to Cyan
        const t = normalized / 0.2;
        r = 0;
        g = Math.floor(255 * t);
        b = 255;
    } else if (normalized < 0.4) {
        // Cyan to Green
        const t = (normalized - 0.2) / 0.2;
        r = 0;
        g = 255;
        b = Math.floor(255 * (1 - t));
    } else if (normalized < 0.6) {
        // Green to Yellow
        const t = (normalized - 0.4) / 0.2;
        r = Math.floor(255 * t);
        g = 255;
        b = 0;
    } else if (normalized < 0.8) {
        // Yellow to Orange
        const t = (normalized - 0.6) / 0.2;
        r = 255;
        g = Math.floor(255 * (1 - t * 0.6));
        b = 0;
    } else {
        // Orange to Red
        const t = (normalized - 0.8) / 0.2;
        r = 255;
        g = Math.floor(102 * (1 - t));
        b = 0;
    }
    
    return `rgb(${r}, ${g}, ${b})`;
}

function findNearestIndex(arr, value) {
    let minDiff = Infinity;
    let index = 0;
    
    for (let i = 0; i < arr.length; i++) {
        const diff = Math.abs(arr[i] - value);
        if (diff < minDiff) {
            minDiff = diff;
            index = i;
        }
    }
    
    return index;
}

// 2D Disc Visualization
function draw2DDisc(peakTemp, materialLimit) {
    const canvas = document.getElementById('disc-2d-canvas');
    if (!canvas) return;
    
    const ctx = canvas.getContext('2d');
    const centerX = canvas.width / 2;
    const centerY = canvas.height / 2;
    
    // Clear canvas
    ctx.fillStyle = '#000';
    ctx.fillRect(0, 0, canvas.width, canvas.height);
    
    // Temperature color
    const tempRatio = peakTemp / materialLimit;
    let color;
    if (tempRatio < 0.5) {
        color = '#00ff00'; // Green - cool
    } else if (tempRatio < 0.7) {
        color = '#ffff00'; // Yellow - warm
    } else if (tempRatio < 0.9) {
        color = '#ff8800'; // Orange - hot
    } else {
        color = '#ff0000'; // Red - critical
    }
    
    // Draw outer disc
    ctx.beginPath();
    ctx.arc(centerX, centerY, 120, 0, Math.PI * 2);
    ctx.fillStyle = color;
    ctx.fill();
    ctx.strokeStyle = '#fff';
    ctx.lineWidth = 2;
    ctx.stroke();
    
    // Draw inner hole
    ctx.beginPath();
    ctx.arc(centerX, centerY, 60, 0, Math.PI * 2);
    ctx.fillStyle = '#000';
    ctx.fill();
    ctx.strokeStyle = '#fff';
    ctx.lineWidth = 2;
    ctx.stroke();
    
    // Draw cooling vents (spokes)
    for (let i = 0; i < 8; i++) {
        const angle = (i / 8) * Math.PI * 2;
        const x1 = centerX + Math.cos(angle) * 65;
        const y1 = centerY + Math.sin(angle) * 65;
        const x2 = centerX + Math.cos(angle) * 115;
        const y2 = centerY + Math.sin(angle) * 115;
        
        ctx.beginPath();
        ctx.moveTo(x1, y1);
        ctx.lineTo(x2, y2);
        ctx.strokeStyle = '#333';
        ctx.lineWidth = 8;
        ctx.stroke();
    }
    
    // Temperature text
    ctx.fillStyle = '#fff';
    ctx.font = 'bold 32px Arial';
    ctx.textAlign = 'center';
    ctx.textBaseline = 'middle';
    ctx.fillText(`${peakTemp.toFixed(0)}°C`, centerX, centerY);
    
    // Status text
    ctx.font = 'bold 14px Arial';
    const status = peakTemp <= materialLimit ? 'SAFE' : 'OVER LIMIT';
    ctx.fillStyle = peakTemp <= materialLimit ? '#00ff00' : '#ff0000';
    ctx.fillText(status, centerX, centerY + 30);
}

console.log('F1 Brake Thermal Simulator initialized');

async function runOptimization() {
    const params = {
        track: trackSelect.value,
        material: materialSelect.value,
        laps: parseInt(lapsInput.value),
        weather: weatherSelect.value
    };

    loadingDiv.style.display = 'block';
    resultsPanel.style.display = 'none';
    optimizeBtn.disabled = true;
    simulateBtn.disabled = true;

    const progressBar = document.getElementById('progress-bar');
    const statusText = document.getElementById('loading-status');
    
    progressBar.style.width = '0%';
    statusText.textContent = 'Running optimization (20 configurations)...';

    try {
        let progress = 0;
        const progressInterval = setInterval(() => {
            progress += Math.random() * 5;
            if (progress > 95) progress = 95;
            progressBar.style.width = `${progress}%`;
        }, 1000);

        const response = await fetch(`${API_URL}/optimize`, {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json'
            },
            body: JSON.stringify(params)
        });

        const result = await response.json();

        clearInterval(progressInterval);
        progressBar.style.width = '100%';
        statusText.textContent = 'Optimization complete!';

        if (result.success) {
            await new Promise(resolve => setTimeout(resolve, 500));
            displayOptimizationResults(result);
        } else {
            alert('Optimization failed!');
        }
    } catch (error) {
        console.error('Error:', error);
        alert('Failed to connect to API. Make sure the backend is running!');
    } finally {
        loadingDiv.style.display = 'none';
        optimizeBtn.disabled = false;
        simulateBtn.disabled = false;
    }
}

function displayOptimizationResults(result) {
    resultsPanel.style.display = 'block';
    
    // Clear previous content
    resultsPanel.innerHTML = `
        <div class="optimization-results">
            <h2>🔧 Cooling Optimization Results</h2>
            
            <div class="optimization-cards">
                <div class="opt-card best-overall">
                    <h3>🏆 Best Overall</h3>
                    <p><strong>Cooling:</strong> ${result.best_overall.cooling_eff}</p>
                    <p><strong>Channels:</strong> ${result.best_overall.channel_config}</p>
                    <p><strong>Peak Temp:</strong> ${result.best_overall.peak_temp.toFixed(1)}°C</p>
                    <p><strong>Drag:</strong> ${result.best_overall.drag_penalty.toFixed(1)} pts</p>
                    <p><strong>Weight:</strong> +${result.best_overall.weight_kg.toFixed(2)} kg</p>
                </div>
                
                <div class="opt-card coolest">
                    <h3>❄️ Coolest Config</h3>
                    <p><strong>Cooling:</strong> ${result.coolest.cooling_eff}</p>
                    <p><strong>Channels:</strong> ${result.coolest.channel_config}</p>
                    <p><strong>Peak Temp:</strong> ${result.coolest.peak_temp.toFixed(1)}°C</p>
                    <p><strong>Drag:</strong> ${result.coolest.drag_penalty.toFixed(1)} pts</p>
                    <p><strong>Weight:</strong> +${result.coolest.weight_kg.toFixed(2)} kg</p>
                </div>
                
                <div class="opt-card best-aero">
                    <h3>🏎️ Best Aero</h3>
                    <p><strong>Cooling:</strong> ${result.best_aero.cooling_eff}</p>
                    <p><strong>Channels:</strong> ${result.best_aero.channel_config}</p>
                    <p><strong>Peak Temp:</strong> ${result.best_aero.peak_temp.toFixed(1)}°C</p>
                    <p><strong>Drag:</strong> ${result.best_aero.drag_penalty.toFixed(1)} pts</p>
                    <p><strong>Weight:</strong> +${result.best_aero.weight_kg.toFixed(2)} kg</p>
                </div>
            </div>
            
            <button onclick="location.reload()" class="btn-primary" style="margin-top: 30px;">Run New Simulation</button>
        </div>
    `;
}

function drawHotspotChart(hotspotData) {
    const canvas = document.createElement('canvas');
    canvas.id = 'hotspot-chart';
    canvas.style.marginTop = '30px';
    
    // Add canvas after energy chart
    const energyChartContainer = document.getElementById('energy-chart').parentElement;
    const hotspotContainer = document.createElement('div');
    hotspotContainer.className = 'chart-container';
    hotspotContainer.style.marginTop = '30px';
    hotspotContainer.appendChild(canvas);
    energyChartContainer.parentElement.insertBefore(hotspotContainer, energyChartContainer.nextSibling);
    
    const ctx = canvas.getContext('2d');

    new Chart(ctx, {
        type: 'line',
        data: {
            labels: hotspotData.time,
            datasets: [
                {
                    label: 'Hotspot Temperature (°C)',
                    data: hotspotData.temperature,
                    borderColor: '#ff0000',
                    backgroundColor: 'rgba(255, 0, 0, 0.1)',
                    borderWidth: 3,
                    fill: true,
                    yAxisID: 'y',
                    tension: 0.4
                },
                {
                    label: 'Hotspot Angle (°)',
                    data: hotspotData.angle,
                    borderColor: '#00ffff',
                    backgroundColor: 'rgba(0, 255, 255, 0.1)',
                    borderWidth: 2,
                    fill: false,
                    yAxisID: 'y2',
                    tension: 0.4
                }
            ]
        },
        options: {
            responsive: true,
            maintainAspectRatio: false,
            plugins: {
                title: {
                    display: true,
                    text: '2D Analysis: Hotspot Tracking',
                    font: { size: 18, weight: 'bold' }
                }
            },
            scales: {
                x: {
                    title: {
                        display: true,
                        text: 'Time (seconds)',
                        font: { size: 14, weight: 'bold' }
                    }
                },
                y: {
                    title: {
                        display: true,
                        text: 'Temperature (°C)',
                        font: { size: 14, weight: 'bold' }
                    }
                },
                y2: {
                    position: 'right',
                    title: {
                        display: true,
                        text: 'Angular Position (°)',
                        font: { size: 12, weight: 'bold' }
                    },
                    min: 0,
                    max: 360,
                    grid: {
                        drawOnChartArea: false
                    }
                }
            }
        }
    });
}

function displayHeatmap(heatmap) {
    // Simple heatmap display using text
    const hotspotContainer = document.createElement('div');
    hotspotContainer.className = 'heatmap-info';
    hotspotContainer.style.marginTop = '20px';
    hotspotContainer.style.padding = '20px';
    hotspotContainer.style.background = 'rgba(0, 0, 0, 0.3)';
    hotspotContainer.style.borderRadius = '10px';
    hotspotContainer.innerHTML = `
        <h3 style="color: #e10600; margin-bottom: 15px;">🔥 2D Temperature Distribution</h3>
        <p style="color: #ccc;">Radial nodes: ${heatmap.radial.length}</p>
        <p style="color: #ccc;">Angular nodes: ${heatmap.angular.length}</p>
        <p style="color: #00ff00; font-weight: bold; margin-top: 10px;">
            ✓ 2D hotspot analysis complete
        </p>
    `;
    
    document.getElementById('results-panel').appendChild(hotspotContainer);
}