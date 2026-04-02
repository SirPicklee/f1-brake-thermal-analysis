"""
Flask API for F1 Brake Thermal Simulation
==========================================
REST API to serve simulation results to frontend
"""

from flask import Flask, request, jsonify
from flask_cors import CORS
import numpy as np
from thermal_solver import BrakeDiscThermalSolver
from material_lib import get_material, MATERIALS
from track_profiles import get_track, TRACKS
from track_profiles import get_track, TRACKS
from thermal_solver_2d import BrakeDiscThermalSolver2D
from thermal_stress import ThermalStressAnalyzer
from optimizer import CoolingOptimizer
from pad_wear import PadWearAnalyzer
from brake_balance import BrakeBalanceOptimizer
from glazing_risk import GlazingRiskAnalyzer
from compound_selection import CompoundSelectionAdvisor
from tire_temp_correlation import TireTempCorrelation
from driver_input import DriverInputSimulator
from track_visualization import TrackVisualization
from comparison_analyzer import ComparisonAnalyzer
from stint_degradation import StintDegradationAnalyzer
from race_strategy import RaceStrategyAdvisor
from predictive_maintenance import PredictiveMaintenanceAnalyzer
from ai_optimizer import AIOptimizer

app = Flask(__name__)
CORS(app)  # Allow frontend to connect

# F1 geometry (constant)
GEOMETRY = {
    'inner_radius': 0.140,
    'outer_radius': 0.165,
    'thickness': 0.028
}

@app.route('/api/materials', methods=['GET'])
def get_materials():
    """Get list of available materials"""
    materials = []
    for key, mat in MATERIALS.items():
        materials.append({
            'id': key,
            'name': mat.name,
            'max_temp': mat.max_temp,
            'friction': mat.friction_coeff
        })
    return jsonify(materials)

@app.route('/api/tracks', methods=['GET'])
def get_tracks():
    """Get list of available tracks"""
    tracks = []
    for key, track in TRACKS.items():
        tracks.append({
            'id': key,
            'name': track.name,
            'lap_time': track.lap_time,
            'brake_zones': len(track.brake_zones)
        })
    return jsonify(tracks)

@app.route('/api/simulate', methods=['POST'])
def simulate():
    """Run simulation with given parameters"""
    data = request.json
    
    # Get parameters
    track_name = data.get('track', 'monaco')
    material_name = data.get('material', 'carbon_carbon')
    n_laps = data.get('laps', 3)
    cooling_eff = data.get('cooling', 25.0)
    weather = data.get('weather', 'dry')  # 'dry' or 'wet'
    is_wet = (weather == 'wet')
    print(f"🌧️ Weather: {weather}, is_wet: {is_wet}")
    channel_config = data.get('channels', 'none')
    pad_compound = data.get('pad_compound', 'medium')  # Pad compound type
    tire_compound = data.get('tire_compound', 'medium')  # Tire compound
    driver_style = data.get('driver_style', 'smooth')  # Driver style
    brake_balance = data.get('brake_balance', 'auto')  # 'auto' or custom values
    print(f"🌧️ Weather: {weather}, is_wet: {is_wet}")
    
    # Get track and material
    track = get_track(track_name)
    material = get_material(material_name)
    
    # Calculate optimal brake balance
    track_type = 'technical' if track_name == 'monaco' else 'high_speed' if track_name == 'monza' else 'balanced'
    balance_result = BrakeBalanceOptimizer.calculate_optimal_balance(track_type, weather)
    
    # Create solver
    solver = BrakeDiscThermalSolver(
        GEOMETRY,
        material.get_properties(),
        n_nodes=50
    )
    
    # Create pad wear analyzer
    pad_analyzer = PadWearAnalyzer(compound=pad_compound, initial_thickness=12.0)
    
    # Create glazing risk analyzer
    glazing_analyzer = GlazingRiskAnalyzer(compound=pad_compound)

    # Create tire temperature tracker
    tire_tracker = TireTempCorrelation(tire_compound=tire_compound)
    
    # Simulation
    dt = 0.1
    total_time = track.lap_time * n_laps
    n_steps = int(total_time / dt)
    
    # Storage
    time_data = []
    temp_max_data = []
    temp_avg_data = []
    power_data = []
    fade_data = []
    energy_input = []  # Total braking energy (J)
    energy_stored = []  # Energy stored as heat in disc (J)
    warping_risk = []  # Thermal gradient risk
    stress_data_history = []  # Thermal stress tracking
    
    # Lap-by-lap tracking
    lap_data = []
    current_lap = 0
    lap_max_temps = []
    
    # Run
    for i in range(n_steps):
        current_time = i * dt
        power, velocity = track.get_braking_power(current_time)
        
        # Apply driver input modification
        if power > 0:
            driver_mod = DriverInputSimulator.apply_driver_style(
                power, dt, driver_style
            )
            power = driver_mod['power']
        
        T = solver.solve_timestep(dt, power, velocity, cooling_efficiency=cooling_eff, 
                                 is_wet=is_wet, channel_config=channel_config)
        
        time_data.append(current_time)
        temp_max = float(np.max(T))
        temp_max_data.append(temp_max)
        temp_avg_data.append(float(np.mean(T)))
        power_data.append(float(power / 1000))  # kW
        
        # Calculate brake fade
        avg_temp = solver.current_avg_temp
        current_friction = material.get_friction_at_temp(avg_temp)
        fade_percent = (current_friction / material.friction_coeff) * 100
        fade_data.append(float(fade_percent))
        
        # Warping risk: thermal gradient across disc
        temp_gradient = np.max(T) - np.min(T)  # Max temp difference
        # Risk threshold: >300°C difference = high risk
        risk_percent = min(100, (temp_gradient / 300.0) * 100)
        warping_risk.append(float(risk_percent))
        
        # Thermal stress analysis
        stress_result = ThermalStressAnalyzer.calculate_thermal_stress(T, material_name)
        stress_data_history.append(stress_result)
        
        # Pad wear (only during braking)
        if power > 0:
            pad_analyzer.calculate_wear(power, dt, avg_temp)
        
        # Glazing risk (continuous monitoring)
        glazing_analyzer.update_glazing_risk(avg_temp, dt)
        
        # Tire temperature (heat transfer from disc)
        tire_tracker.calculate_tire_temp(np.max(T), velocity, dt)
        
        # Energy balance calculation
        # Total energy input so far (integral of power over time)
        total_energy_in = sum(power_data) * dt * 1000  # Convert kW to W, multiply by dt
        energy_input.append(float(total_energy_in / 1000))  # Store in kJ
        
        # Energy stored in disc (mass * cp * temperature rise)
        disc_mass = material.rho * np.pi * (GEOMETRY['outer_radius']**2 - 
                                            GEOMETRY['inner_radius']**2) * GEOMETRY['thickness']
        temp_rise = np.mean(T) - 20.0  # Above ambient
        stored_energy = disc_mass * material.cp * temp_rise
        energy_stored.append(float(stored_energy / 1000))  # Store in kJ
        
        # Track lap completion
        lap_number = int(current_time / track.lap_time) + 1
        if lap_number > current_lap:
            if current_lap > 0:
                lap_data.append({
                    'lap': current_lap,
                    'max_temp': max(lap_max_temps),
                    'avg_temp': sum(lap_max_temps) / len(lap_max_temps)
                })
            current_lap = lap_number
            lap_max_temps = []
        
        lap_max_temps.append(temp_max)
    
    # Last lap
    if lap_max_temps:
        lap_data.append({
            'lap': current_lap,
            'max_temp': max(lap_max_temps),
            'avg_temp': sum(lap_max_temps) / len(lap_max_temps)
        })
    
    # Results
    peak_temp = max(temp_max_data)
    
    # Brake zones info
    brake_zones_info = []
    for zone in track.brake_zones:
        brake_zones_info.append({
            'name': zone.name,
            'duration': zone.duration,
            'power': zone.power / 1000,
            'entry_speed': zone.entry_speed
        })
    
    # Add to AI learning history
    AIOptimizer.add_simulation(
        track=track_name,
        material=material_name,
        cooling=cooling_eff,
        channels=channel_config,
        weather=weather,
        pad_compound=pad_compound,
        peak_temp=peak_temp,
        material_limit=material.max_temp,
        pad_wear=12.0 - pad_analyzer.get_status()['current_thickness_mm'],
        glazing_risk=glazing_analyzer.get_status()['glazing_risk_percent']
    )
    
    return jsonify({
        'success': True,
        'peak_temp': peak_temp,
        'material_limit': material.max_temp,
        'within_limits': peak_temp <= material.max_temp,
        'track_name': track.name,
        'brake_zones': brake_zones_info,
        'lap_breakdown': lap_data,
        'stress_analysis': {
            'final': stress_data_history[-1] if stress_data_history else None,
            'max_stress': max([s['von_mises_mpa'] for s in stress_data_history]) if stress_data_history else 0,
            'risk_level': ThermalStressAnalyzer.assess_cracking_risk(stress_data_history[-1]) if stress_data_history else 'UNKNOWN'
        },
        'pad_wear': pad_analyzer.get_status(),
        'brake_balance': balance_result,
        'glazing_risk': glazing_analyzer.get_status(),
        'compound_analysis': {
            'current': CompoundSelectionAdvisor.get_trade_off_analysis(pad_compound),
            'comparison': CompoundSelectionAdvisor.compare_compounds(track.name, peak_temp)
        },
        'tire_temp': tire_tracker.get_status(),
        'driver_analysis': {
            'style': driver_style,
            'comparison': DriverInputSimulator.get_style_comparison()
        },
        'track_layout': TrackVisualization.get_track_layout(track_name),
        'data': {
            'time': time_data,
            'temp_max': temp_max_data,
            'temp_avg': temp_avg_data,
            'power': power_data,
            'fade': fade_data,
            'energy_input': energy_input,
            'energy_stored': energy_stored,
            'warping_risk': warping_risk
        }
    })

@app.route('/api/simulate_2d', methods=['POST'])
def simulate_2d():
    """Run 2D simulation with hotspot detection"""
    data = request.json
    
    track_name = data.get('track', 'monaco')
    material_name = data.get('material', 'carbon_carbon')
    n_laps = data.get('laps', 3)
    cooling_eff = data.get('cooling', 25.0)
    weather = data.get('weather', 'dry')
    is_wet = (weather == 'wet')
    channel_config = data.get('channels', 'none')
    
    track = get_track(track_name)
    material = get_material(material_name)
    
    # Create 2D solver (smaller grid for speed)
    solver = BrakeDiscThermalSolver2D(
        GEOMETRY,
        material.get_properties(),
        n_radial=20,
        n_angular=24
    )
    
    dt = 0.02  # Larger timestep for speed
    total_time = track.lap_time * n_laps
    n_steps = int(total_time / dt)
    print(f"2D Sim: {n_steps} steps, {total_time}s total")
    
    # Storage
    time_data = []
    hotspot_temps = []
    hotspot_radii = []
    hotspot_angles = []
    
    # Run
    for i in range(n_steps):
        current_time = i * dt
        power, velocity = track.get_braking_power(current_time)
        if i % 100 == 0:
            print(f"Step {i}: power={power/1000:.1f}kW, max_temp={np.max(solver.T):.1f}°C")
    
        T_field = solver.solve_timestep_2d(dt, power, velocity,
                                          cooling_efficiency=cooling_eff,
                                          is_wet=is_wet)
        
        # Track hotspot
        r_hot, theta_hot, T_hot = solver.get_hotspot()
        time_data.append(current_time)
        hotspot_temps.append(float(T_hot))
        hotspot_radii.append(float(r_hot * 1000))  # Convert to mm
        hotspot_angles.append(float(np.degrees(theta_hot)))  # Convert to degrees
    
    peak_temp = max(hotspot_temps)
    
    # Final heatmap (clean NaN values)
    temps_clean = np.nan_to_num(solver.T, nan=20.0)  # Replace NaN with ambient temp
    
    # Debug heatmap
    print(f"🔥 Heatmap temps - min: {np.min(temps_clean):.1f}, max: {np.max(temps_clean):.1f}")
    
    # Use current temperatures (more dynamic with rotation)
    temps_current = solver.T
    temps_current_clean = np.nan_to_num(temps_current, nan=20.0)
    
    heatmap = {
        'radial': [float(r * 1000) for r in solver.r],
        'angular': [float(np.degrees(t)) for t in solver.theta],
        'temperatures': temps_current_clean.tolist()
    }
    
    # Clean NaN values
    hotspot_temps = [float(t) if not np.isnan(t) else 0.0 for t in hotspot_temps]
    hotspot_radii = [float(r) if not np.isnan(r) else 0.0 for r in hotspot_radii]
    hotspot_angles = [float(a) if not np.isnan(a) else 0.0 for a in hotspot_angles]
    
    peak_temp = max(hotspot_temps)
    
    return jsonify({
        'success': True,
        'peak_temp': peak_temp,
        'material_limit': material.max_temp,
        'within_limits': peak_temp <= material.max_temp,
        'hotspot_data': {
            'time': time_data,
            'temperature': hotspot_temps,
            'radius': hotspot_radii,
            'angle': hotspot_angles
        },
        'heatmap': heatmap
    })
    
@app.route('/api/optimize', methods=['POST'])
def optimize_cooling():
    """Run cooling optimization"""
    data = request.json
    
    track_name = data.get('track', 'monaco')
    material_name = data.get('material', 'carbon_carbon')
    weather = data.get('weather', 'dry')
    n_laps = data.get('laps', 3)
    
    print(f"🔧 Starting optimization for {track_name}...")
    
    # Run optimization
    results = CoolingOptimizer.optimize(track_name, material_name, weather, n_laps)
    
    return jsonify({
        'success': True,
        'best_overall': results['best_overall'],
        'coolest': results['coolest'],
        'best_aero': results['best_aero'],
        'all_configs': results['configurations']
    })
@app.route('/api/compare', methods=['POST'])

def compare_configurations():
    """Compare two configurations side-by-side"""
    data = request.json
    
    config_a_params = data.get('config_a', {})
    config_b_params = data.get('config_b', {})
    
    print(f"🔄 Running comparison...")
    
    # Run simulation A
    result_a = run_single_simulation(config_a_params)
    
    # Run simulation B
    result_b = run_single_simulation(config_b_params)
    
    # Compare results
    comparison = ComparisonAnalyzer.compare_configurations(result_a, result_b)
    
    return jsonify({
        'success': True,
        'config_a': result_a,
        'config_b': result_b,
        'comparison': comparison
    })

@app.route('/api/stint', methods=['POST'])
def simulate_stint():
    """Run multi-lap stint simulation"""
    data = request.json
    
    # Get parameters
    track_name = data.get('track', 'monaco')
    material_name = data.get('material', 'carbon_carbon')
    n_laps = data.get('laps', 20)
    cooling_eff = data.get('cooling', 25.0)
    weather = data.get('weather', 'dry')
    is_wet = (weather == 'wet')
    channel_config = data.get('channels', 'none')
    pad_compound = data.get('pad_compound', 'medium')
    
    print(f"🏁 Running {n_laps}-lap stint simulation...")
    
    track = get_track(track_name)
    material = get_material(material_name)
    
    # Create stint analyzer
    stint_analyzer = StintDegradationAnalyzer(
        initial_disc_condition=100.0,
        initial_pad_thickness=12.0
    )
    
    # Run base lap
    solver = BrakeDiscThermalSolver(
        GEOMETRY,
        material.get_properties(),
        n_nodes=30
    )
    
    dt = 0.2
    lap_time = track.lap_time
    n_steps_per_lap = int(lap_time / dt)
    
    base_peak_temps = []
    base_avg_temps = []
    
    for i in range(n_steps_per_lap):
        current_time = i * dt
        power, velocity = track.get_braking_power(current_time)
        
        T = solver.solve_timestep(dt, power, velocity, 
                                 cooling_efficiency=cooling_eff,
                                 is_wet=is_wet,
                                 channel_config=channel_config)
        
        base_peak_temps.append(float(np.max(T)))
        base_avg_temps.append(float(np.mean(T)))
    
    base_peak = max(base_peak_temps)
    base_avg = np.mean(base_avg_temps)
    
    # Simulate degradation
    lap_data = []
    
    for lap in range(1, n_laps + 1):
        lap_deg = stint_analyzer.calculate_lap_degradation(
            lap, base_peak, base_avg, pad_compound
        )
        lap_data.append(lap_deg)
    
    prediction = stint_analyzer.predict_stint_length(
        material.max_temp, base_peak
    )
    
    summary = stint_analyzer.get_stint_summary()
    
    return jsonify({
        'success': True,
        'base_peak_temp': base_peak,
        'base_avg_temp': base_avg,
        'material_limit': material.max_temp,
        'lap_data': lap_data,
        'prediction': prediction,
        'summary': summary
    })

@app.route('/api/strategy', methods=['POST'])
def calculate_race_strategy():
    """Calculate optimal race strategy"""
    data = request.json
    
    race_laps = data.get('race_laps', 50)
    pad_compound = data.get('pad_compound', 'medium')
    tire_compound = data.get('tire_compound', 'medium')
    
    print(f"📊 Calculating race strategy for {race_laps} laps...")
    
    # Wear rates by compound
    wear_rates = {
        'soft': 0.05,
        'medium': 0.03,
        'hard': 0.02
    }
    
    wear_rate = wear_rates.get(pad_compound, 0.03)
    
    # Calculate pit strategy
    strategy = RaceStrategyAdvisor.calculate_pit_strategy(
        race_laps=race_laps,
        wear_rate_mm_per_lap=wear_rate,
        initial_pad_thickness=12.0,
        initial_disc_condition=100.0
    )
    
    # Analyze tire-brake compatibility
    compatibility = RaceStrategyAdvisor.analyze_tire_brake_correlation(
        pad_compound, tire_compound
    )
    
    return jsonify({
        'success': True,
        'race_laps': race_laps,
        'pad_compound': pad_compound,
        'tire_compound': tire_compound,
        'strategy': strategy,
        'compatibility': compatibility
    })

@app.route('/api/maintenance', methods=['POST'])
def predict_maintenance():
    """Predict component maintenance needs"""
    data = request.json
    
    # Component data
    current_thickness = data.get('pad_thickness', 12.0)
    wear_rate = data.get('wear_rate', 0.03)
    disc_condition = data.get('disc_condition', 100.0)
    thermal_cycles = data.get('thermal_cycles', 0)
    glazing_risk = data.get('glazing_risk', 0.0)
    laps_per_session = data.get('laps_per_session', 50)
    
    print(f"🔧 Analyzing component health...")
    
    # Analyze health
    health = PredictiveMaintenanceAnalyzer.analyze_component_health(
        current_thickness=current_thickness,
        wear_rate=wear_rate,
        disc_condition=disc_condition,
        thermal_cycles=thermal_cycles,
        glazing_risk=glazing_risk
    )
    
    # Predict replacement timing
    prediction = PredictiveMaintenanceAnalyzer.predict_replacement_timing(
        wear_rate=wear_rate,
        current_thickness=current_thickness,
        laps_per_session=laps_per_session
    )
    
    return jsonify({
        'success': True,
        'health_report': health,
        'replacement_prediction': prediction
    })

@app.route('/api/ai-optimize', methods=['POST'])
def ai_optimize():
    """Get AI-powered configuration recommendation"""
    data = request.json
    
    track = data.get('track', 'monaco')
    material = data.get('material', 'carbon_carbon')
    weather = data.get('weather', 'dry')
    laps = data.get('laps', 3)
    
    print(f"🤖 AI optimizing for {track} ({weather})...")
    
    # Get AI recommendation
    recommendation = AIOptimizer.optimize_for_track(track, material, weather, laps)
    
    # Get learning stats
    stats = AIOptimizer.get_learning_stats()
    
    return jsonify({
        'success': True,
        'recommendation': recommendation,
        'learning_stats': stats
    })

def run_single_simulation(params: dict) -> dict:
    """Helper function to run a single simulation"""
    # Extract parameters
    track_name = params.get('track', 'monaco')
    material_name = params.get('material', 'carbon_carbon')
    n_laps = params.get('laps', 3)
    cooling_eff = params.get('cooling', 25.0)
    weather = params.get('weather', 'dry')
    is_wet = (weather == 'wet')
    channel_config = params.get('channels', 'none')
    pad_compound = params.get('pad_compound', 'medium')
    driver_style = params.get('driver_style', 'smooth')
    
    # Get track and material
    track = get_track(track_name)
    material = get_material(material_name)
    
    # Create solver
    solver = BrakeDiscThermalSolver(
        GEOMETRY,
        material.get_properties(),
        n_nodes=30  # Smaller for speed
    )
    
    # Run simplified simulation (faster)
    dt = 0.2
    total_time = track.lap_time * n_laps
    n_steps = int(total_time / dt)
    
    temp_max_data = []
    fade_data = []
    
    # Create pad analyzer
    pad_analyzer = PadWearAnalyzer(compound=pad_compound, initial_thickness=12.0)
    
    for i in range(n_steps):
        current_time = i * dt
        power, velocity = track.get_braking_power(current_time)
        
        # Apply driver style
        if power > 0:
            driver_mod = DriverInputSimulator.apply_driver_style(
                power, dt, driver_style
            )
            power = driver_mod['power']
        
        T = solver.solve_timestep(dt, power, velocity, 
                                 cooling_efficiency=cooling_eff,
                                 is_wet=is_wet, 
                                 channel_config=channel_config)
        
        temp_max_data.append(float(np.max(T)))
        
        avg_temp = solver.current_avg_temp
        current_friction = material.get_friction_at_temp(avg_temp)
        fade_percent = (current_friction / material.friction_coeff) * 100
        fade_data.append(float(fade_percent))
        
        # Pad wear
        if power > 0:
            pad_analyzer.calculate_wear(power, dt, avg_temp)
    
    peak_temp = max(temp_max_data)
    
    return {
        'peak_temp': peak_temp,
        'material_limit': material.max_temp,
        'within_limits': peak_temp <= material.max_temp,
        'data': {
            'temp_max': temp_max_data,
            'fade': fade_data
        },
        'pad_wear': pad_analyzer.get_status(),
        'config_name': f"{track_name}_{material_name}_{cooling_eff}_{channel_config}"
    }

if __name__ == '__main__':
    print("🚀 F1 Brake Thermal API Server")
    print("=" * 50)
    print("API running on: http://localhost:5000")
    print("Endpoints:")
    print("  GET  /api/materials")
    print("  GET  /api/tracks")
    print("  POST /api/simulate")
    print("=" * 50)
    app.run(debug=True, port=5000)