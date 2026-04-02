"""
Driver Input Simulation
=======================
Simulate different driver braking styles and timing
"""

import numpy as np

class DriverInputSimulator:
    """
    Model driver braking behavior variations
    
    Factors:
    - Brake application timing (early vs late)
    - Brake pressure modulation (smooth vs aggressive)
    - Trail braking technique
    """
    
    DRIVER_PROFILES = {
        'aggressive': {
            'name': 'Aggressive Style',
            'brake_delay': -0.1,      # Brake 0.1s earlier
            'max_pressure': 1.0,      # 100% brake force
            'modulation': 0.2,        # Sharp inputs (20% smoothing)
            'trail_braking': 0.3      # 30% brake into corner
        },
        'smooth': {
            'name': 'Smooth Style',
            'brake_delay': 0.0,       # Standard timing
            'max_pressure': 0.95,     # 95% brake force
            'modulation': 0.8,        # Gentle inputs (80% smoothing)
            'trail_braking': 0.5      # 50% trail braking
        },
        'conservative': {
            'name': 'Conservative Style',
            'brake_delay': 0.2,       # Brake 0.2s late
            'max_pressure': 0.85,     # 85% brake force
            'modulation': 0.6,        # Moderate smoothing
            'trail_braking': 0.2      # 20% trail braking
        }
    }
    
    @staticmethod
    def apply_driver_style(braking_power: float, duration: float,
                          driver_style: str = 'smooth') -> dict:
        """
        Modify braking power based on driver style
        
        Parameters:
        -----------
        braking_power : float
            Base braking power (W)
        duration : float
            Braking duration (s)
        driver_style : str
            Driver profile ('aggressive', 'smooth', 'conservative')
        
        Returns:
        --------
        modified_braking : dict
            {
                'power': float,
                'duration': float,
                'peak_temp_impact': float
            }
        """
        profile = DriverInputSimulator.DRIVER_PROFILES.get(
            driver_style,
            DriverInputSimulator.DRIVER_PROFILES['smooth']
        )
        
        # Adjust braking power
        modified_power = braking_power * profile['max_pressure']
        
        # Adjust duration (earlier/later braking)
        modified_duration = duration + profile['brake_delay']
        modified_duration = max(0.1, modified_duration)  # Minimum 0.1s
        
        # Estimate temperature impact
        # Aggressive = shorter, harder braking = higher peak temps
        # Conservative = longer, gentler = lower peak temps
        if driver_style == 'aggressive':
            temp_impact = 1.15  # +15% peak temp
        elif driver_style == 'conservative':
            temp_impact = 0.90  # -10% peak temp
        else:
            temp_impact = 1.0   # Neutral
        
        return {
            'power': modified_power,
            'duration': modified_duration,
            'peak_temp_impact': temp_impact,
            'style_name': profile['name']
        }
    
    @staticmethod
    def get_style_comparison() -> dict:
        """Compare all driver styles"""
        comparison = {}
        
        for style, profile in DriverInputSimulator.DRIVER_PROFILES.items():
            comparison[style] = {
                'name': profile['name'],
                'characteristics': []
            }
            
            if profile['brake_delay'] < 0:
                comparison[style]['characteristics'].append("✅ Early braking - more time to cool")
            elif profile['brake_delay'] > 0:
                comparison[style]['characteristics'].append("⚠️ Late braking - higher peak temps")
            
            if profile['max_pressure'] >= 0.95:
                comparison[style]['characteristics'].append("⚠️ Maximum brake force - high thermal stress")
            else:
                comparison[style]['characteristics'].append("✅ Reduced brake force - lower temps")
            
            if profile['modulation'] < 0.3:
                comparison[style]['characteristics'].append("⚠️ Sharp inputs - temperature spikes")
            else:
                comparison[style]['characteristics'].append("✅ Smooth modulation - stable temps")
        
        return comparison