"""
Material Comparison Test
========================
Compare different brake disc materials under same conditions
"""

import numpy as np
import matplotlib.pyplot as plt
from thermal_solver import BrakeDiscThermalSolver
from material_lib import get_material, MATERIALS

# F1 geometry (same for all)
geometry = {
    'inner_radius': 0.140,
    'outer_radius': 0.165,
    'thickness': 0.028
}

# Simulation parameters
simulation_time = 5.0  # seconds
dt = 0.05
braking_power = 500000  # 500 kW
velocity = 80.0  # m/s

# Storage for results
results = {}

print("F1 Brake Disc Material Comparison")
print("=" * 70)
print(f"Test conditions: {braking_power/1000:.0f} kW braking power, {velocity} m/s")
print()

# Run simulation for each material
for mat_name in MATERIALS.keys():
    print(f"Testing: {MATERIALS[mat_name].name}")
    
    # Get material properties
    material = get_material(mat_name)
    
    # Create solver
    solver = BrakeDiscThermalSolver(
        geometry, 
        material.get_properties(), 
        n_nodes=50
    )
    
    # Store temperature history
    time_history = []
    temp_history = []
    
    # Run simulation
    n_steps = int(simulation_time / dt)
    for i in range(n_steps):
        T = solver.solve_timestep(dt, braking_power, velocity)
        time_history.append(solver.current_time)
        temp_history.append(np.max(T))
    
    # Store results
    results[mat_name] = {
        'name': material.name,
        'time': np.array(time_history),
        'temp': np.array(temp_history),
        'final_temp': np.max(T),
        'max_allowed': material.max_temp
    }
    
    print(f"  Final temp: {results[mat_name]['final_temp']:.1f}°C")
    print(f"  Max allowed: {material.max_temp}°C")
    
    if results[mat_name]['final_temp'] > material.max_temp:
        print(f"  ⚠️  EXCEEDED LIMIT!")
    else:
        print(f"  ✓ Within limits")
    print()

# Summary
print("\n" + "=" * 70)
print("SUMMARY:")
print("-" * 70)
for mat_name, data in results.items():
    status = "❌ FAIL" if data['final_temp'] > data['max_allowed'] else "✅ PASS"
    print(f"{data['name']:40s} {data['final_temp']:6.1f}°C  {status}")

print("\n📊 Creating comparison plot...")

# Plot results
plt.figure(figsize=(12, 6))
for mat_name, data in results.items():
    plt.plot(data['time'], data['temp'], linewidth=2, label=data['name'])
    # Show max temp line
    plt.axhline(y=data['max_allowed'], linestyle='--', alpha=0.3)

plt.xlabel('Time (s)', fontsize=12)
plt.ylabel('Peak Temperature (°C)', fontsize=12)
plt.title('F1 Brake Disc Material Comparison - Peak Temperature vs Time', fontsize=14, fontweight='bold')
plt.legend(loc='upper left')
plt.grid(True, alpha=0.3)
plt.tight_layout()
plt.savefig('material_comparison.png', dpi=150)
print("✓ Plot saved: material_comparison.png")