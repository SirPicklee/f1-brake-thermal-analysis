"""
Full Track Simulation
======================
Simulate complete F1 lap with realistic brake zones
"""

import numpy as np
import matplotlib.pyplot as plt
from thermal_solver import BrakeDiscThermalSolver
from material_lib import get_material
from track_profiles import get_track

def simulate_track(track_name: str, material_name: str, n_laps: int = 3):
    """
    Simulate multiple laps on a track
    
    Parameters:
    -----------
    track_name : str
        'monaco', 'monza', 'spa', 'silverstone'
    material_name : str
        'carbon_carbon', 'carbon_ceramic', etc.
    n_laps : int
        Number of laps to simulate
    """
    # Get track and material
    track = get_track(track_name)
    material = get_material(material_name)
    
    # F1 geometry
    geometry = {
        'inner_radius': 0.140,
        'outer_radius': 0.165,
        'thickness': 0.028
    }
    
    # Create solver
    solver = BrakeDiscThermalSolver(
        geometry,
        material.get_properties(),
        n_nodes=50
    )
    
    # Simulation parameters
    dt = 0.1  # time step (s)
    total_time = track.lap_time * n_laps
    n_steps = int(total_time / dt)
    
    # Storage
    time_history = []
    temp_max_history = []
    temp_avg_history = []
    power_history = []
    
    print(f"🏁 Simulating: {track.name}")
    print(f"🔧 Material: {material.name}")
    print(f"📊 {n_laps} laps × {track.lap_time:.1f}s = {total_time:.0f}s total")
    print("=" * 70)
    
    # Run simulation
    for i in range(n_steps):
        current_time = i * dt
        
        # Get braking power for this moment
        power, velocity = track.get_braking_power(current_time)
        
        # Solve one timestep
        T = solver.solve_timestep(dt, power, velocity, cooling_efficiency=25.0)
        
        # Store results
        time_history.append(current_time)
        temp_max_history.append(np.max(T))
        temp_avg_history.append(np.mean(T))
        power_history.append(power / 1000)  # kW
        
        # Print lap completion
        if i > 0 and i % int(track.lap_time / dt) == 0:
            lap_num = int(current_time / track.lap_time)
            print(f"Lap {lap_num}/{n_laps} complete | "
                  f"Peak: {np.max(T):.1f}°C | "
                  f"Avg: {np.mean(T):.1f}°C")
    
    # Final statistics
    final_max = np.max(temp_max_history)
    overall_max = np.max(temp_max_history)
    
    print("=" * 70)
    print(f"✓ Simulation complete!")
    print(f"Peak temperature reached: {overall_max:.1f}°C")
    print(f"Material limit: {material.max_temp:.1f}°C")
    
    if overall_max > material.max_temp:
        print(f"⚠️  EXCEEDED LIMIT by {overall_max - material.max_temp:.1f}°C")
    else:
        print(f"✅ Within safe limits (margin: {material.max_temp - overall_max:.1f}°C)")
    
    # Create detailed plot
    fig, (ax1, ax2) = plt.subplots(2, 1, figsize=(14, 8), sharex=True)
    
    # Temperature plot
    ax1.plot(time_history, temp_max_history, 'r-', linewidth=2, label='Peak Temperature')
    ax1.plot(time_history, temp_avg_history, 'orange', linewidth=1.5, alpha=0.7, label='Average Temperature')
    ax1.axhline(y=material.max_temp, color='darkred', linestyle='--', linewidth=2, label=f'Material Limit ({material.max_temp}°C)')
    ax1.fill_between(time_history, 0, material.max_temp, alpha=0.1, color='green', label='Safe Zone')
    ax1.set_ylabel('Temperature (°C)', fontsize=12, fontweight='bold')
    ax1.set_title(f'{track.name} - {material.name}', fontsize=14, fontweight='bold')
    ax1.legend(loc='upper right')
    ax1.grid(True, alpha=0.3)
    
    # Brake power plot
    ax2.fill_between(time_history, 0, power_history, alpha=0.3, color='blue')
    ax2.plot(time_history, power_history, 'b-', linewidth=1.5, label='Brake Power')
    ax2.set_xlabel('Time (s)', fontsize=12, fontweight='bold')
    ax2.set_ylabel('Brake Power (kW)', fontsize=12, fontweight='bold')
    ax2.set_title('Braking Profile', fontsize=12, fontweight='bold')
    ax2.legend(loc='upper right')
    ax2.grid(True, alpha=0.3)
    
    # Add lap markers
    for lap in range(1, n_laps):
        lap_time = lap * track.lap_time
        ax1.axvline(x=lap_time, color='gray', linestyle=':', alpha=0.5)
        ax2.axvline(x=lap_time, color='gray', linestyle=':', alpha=0.5)
    
    plt.tight_layout()
    filename = f'track_sim_{track_name}_{material_name}.png'
    plt.savefig(filename, dpi=150)
    print(f"📊 Plot saved: {filename}")
    
    return {
        'time': np.array(time_history),
        'temp_max': np.array(temp_max_history),
        'temp_avg': np.array(temp_avg_history),
        'power': np.array(power_history),
        'peak': overall_max
    }


if __name__ == "__main__":
    # Test different scenarios
    scenarios = [
        ('monaco', 'carbon_carbon'),
        ('monza', 'carbon_carbon'),
        ('spa', 'carbon_carbon'),
    ]
    
    results = {}
    
    for track, material in scenarios:
        print("\n" + "=" * 70)
        results[(track, material)] = simulate_track(track, material, n_laps=3)
        print("\n")
    
    # Summary comparison
    print("\n" + "=" * 70)
    print("TRACK COMPARISON SUMMARY:")
    print("-" * 70)
    for (track, material), data in results.items():
        status = "✅" if data['peak'] <= 1000.0 else "⚠️"
        print(f"{status} {track.upper():15s} Peak: {data['peak']:6.1f}°C")