"""
Cooling Duct Optimizer
======================
Find optimal cooling configuration for given constraints
"""

import numpy as np
from thermal_solver import BrakeDiscThermalSolver
from material_lib import get_material
from track_profiles import get_track

class CoolingOptimizer:
    """
    Optimize cooling duct configuration
    
    Objective: Minimize peak temperature
    Constraints: 
    - Aerodynamic drag (higher cooling = more drag)
    - Weight (more channels = more weight)
    """
    
    GEOMETRY = {
        'inner_radius': 0.140,
        'outer_radius': 0.165,
        'thickness': 0.028
    }
    
    @staticmethod
    def calculate_drag_penalty(cooling_eff: float, channel_config: str) -> float:
        """
        Calculate aerodynamic drag penalty
        
        More aggressive cooling = more drag
        
        Returns:
        --------
        drag_points : float
            Drag penalty (0-100, lower is better)
        """
        # Base drag from cooling efficiency
        base_drag = (cooling_eff / 40.0) * 50  # Max 50 points from duct size
        
        # Channel drag
        channel_drag = {
            'none': 0,
            'basic': 10,
            'advanced': 20,
            'extreme': 35
        }.get(channel_config, 0)
        
        return base_drag + channel_drag
    
    @staticmethod
    def calculate_weight_penalty(channel_config: str) -> float:
        """
        Calculate weight penalty from channels
        
        Returns:
        --------
        weight_kg : float
            Additional weight from channels (kg)
        """
        return {
            'none': 0.0,
            'basic': 0.3,      # 300g
            'advanced': 0.5,   # 500g
            'extreme': 0.8     # 800g
        }.get(channel_config, 0.0)
    
    @staticmethod
    def simulate_config(track_name: str, material_name: str, 
                       cooling_eff: float, channel_config: str,
                       weather: str = 'dry', n_laps: int = 3) -> dict:
        """
        Simulate one configuration
        
        Returns:
        --------
        result : dict
            Performance metrics
        """
        track = get_track(track_name)
        material = get_material(material_name)
        
        solver = BrakeDiscThermalSolver(
            CoolingOptimizer.GEOMETRY,
            material.get_properties(),
            n_nodes=30  # Smaller for speed
        )
        
        dt = 0.2  # Larger timestep
        total_time = track.lap_time * n_laps
        n_steps = int(total_time / dt)
        
        is_wet = (weather == 'wet')
        temps = []
        
        for i in range(n_steps):
            current_time = i * dt
            power, velocity = track.get_braking_power(current_time)
            
            T = solver.solve_timestep(dt, power, velocity, 
                                     cooling_efficiency=cooling_eff,
                                     is_wet=is_wet,
                                     channel_config=channel_config)
            temps.append(float(np.max(T)))
        
        peak_temp = max(temps)
        drag_penalty = CoolingOptimizer.calculate_drag_penalty(cooling_eff, channel_config)
        weight_penalty = CoolingOptimizer.calculate_weight_penalty(channel_config)
        
        # Overall score (lower is better)
        # Penalize high temps, drag, and weight
        temp_score = peak_temp / 10.0  # Scale down
        overall_score = temp_score + drag_penalty + (weight_penalty * 10)
        
        return {
            'cooling_eff': cooling_eff,
            'channel_config': channel_config,
            'peak_temp': peak_temp,
            'drag_penalty': drag_penalty,
            'weight_kg': weight_penalty,
            'overall_score': overall_score,
            'within_limits': peak_temp <= material.max_temp
        }
    
    @staticmethod
    def optimize(track_name: str, material_name: str, 
                weather: str = 'dry', n_laps: int = 3) -> dict:
        """
        Run optimization across multiple configurations
        
        Returns:
        --------
        results : dict
            {
                'configurations': [...],
                'best_config': {...},
                'recommendations': {...}
            }
        """
        # Test matrix
        cooling_values = [15, 20, 25, 30, 35]
        channel_configs = ['none', 'basic', 'advanced', 'extreme']
        
        all_configs = []
        
        print(f"🔧 Running optimization: {len(cooling_values) * len(channel_configs)} configurations...")
        
        for cooling in cooling_values:
            for channels in channel_configs:
                result = CoolingOptimizer.simulate_config(
                    track_name, material_name, cooling, channels, weather, n_laps
                )
                all_configs.append(result)
                print(f"  Config: cooling={cooling}, channels={channels} → Temp={result['peak_temp']:.1f}°C")
        
        # Find best (lowest overall score)
        best = min(all_configs, key=lambda x: x['overall_score'])
        
        # Find lowest temp
        coolest = min(all_configs, key=lambda x: x['peak_temp'])
        
        # Find best drag
        best_drag = min(all_configs, key=lambda x: x['drag_penalty'])
        
        return {
            'configurations': all_configs,
            'best_overall': best,
            'coolest': coolest,
            'best_aero': best_drag
        }