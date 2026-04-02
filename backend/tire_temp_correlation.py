"""
Tire Temperature Correlation
=============================
Model heat transfer from brake disc to tire
"""

import numpy as np

class TireTempCorrelation:
    """
    Calculate tire temperature based on brake disc temperature
    
    Heat transfer mechanisms:
    - Radiation from hot disc to tire sidewall
    - Conduction through wheel hub
    - Convection from hot air around disc
    """
    
    TIRE_COMPOUNDS = {
        'soft': {
            'name': 'Soft Tire',
            'optimal_temp_min': 85,
            'optimal_temp_max': 105,
            'max_temp': 120
        },
        'medium': {
            'name': 'Medium Tire',
            'optimal_temp_min': 90,
            'optimal_temp_max': 110,
            'max_temp': 125
        },
        'hard': {
            'name': 'Hard Tire',
            'optimal_temp_min': 95,
            'optimal_temp_max': 115,
            'max_temp': 130
        }
    }
    
    def __init__(self, tire_compound: str = 'medium'):
        """Initialize tire temperature tracker"""
        self.compound = self.TIRE_COMPOUNDS.get(
            tire_compound, 
            self.TIRE_COMPOUNDS['medium']
        )
        self.tire_temp = 25.0  # Ambient start
        self.temp_history = []
        
    def calculate_tire_temp(self, disc_temp: float, velocity: float, 
                           dt: float, ambient: float = 25.0) -> float:
        """
        Calculate tire temperature from disc heat transfer
        
        Parameters:
        -----------
        disc_temp : float
            Brake disc temperature (°C)
        velocity : float
            Vehicle velocity (m/s)
        dt : float
            Timestep (s)
        ambient : float
            Ambient temperature (°C)
        
        Returns:
        --------
        tire_temp : float
            Updated tire temperature (°C)
        """
        # Heat transfer from disc to tire
        # Simplified model: radiation + conduction
        
        # Temperature difference
        delta_T = disc_temp - self.tire_temp
        
        # Heat transfer coefficient (empirical)
        # Higher when disc is very hot
        h_transfer = 0.05 + (disc_temp / 1000.0) * 0.02  # 0.05-0.07
        
        # Cooling from airflow (more cooling at higher speed)
        h_cooling = 0.1 + (velocity / 100.0) * 0.05  # 0.1-0.15
        
        # Temperature change
        dT_heating = h_transfer * delta_T * dt
        dT_cooling = h_cooling * (self.tire_temp - ambient) * dt
        
        # Update tire temperature
        self.tire_temp += dT_heating - dT_cooling
        
        # Clamp to realistic range
        self.tire_temp = max(ambient, min(150, self.tire_temp))
        
        self.temp_history.append(self.tire_temp)
        
        return self.tire_temp
    
    def get_tire_performance(self) -> dict:
        """
        Assess tire performance based on temperature
        
        Returns:
        --------
        performance : dict
        """
        optimal_min = self.compound['optimal_temp_min']
        optimal_max = self.compound['optimal_temp_max']
        max_temp = self.compound['max_temp']
        
        # Calculate grip multiplier (0-1)
        if self.tire_temp < optimal_min:
            # Too cold - reduced grip
            deficit = optimal_min - self.tire_temp
            grip_multiplier = max(0.7, 1.0 - (deficit / 50.0))
            status = 'COLD'
            note = f"Tire undertemp by {deficit:.1f}°C - reduced grip"
            
        elif self.tire_temp <= optimal_max:
            # Optimal window - full grip
            grip_multiplier = 1.0
            status = 'OPTIMAL'
            note = "Tire in optimal temperature window - maximum grip"
            
        elif self.tire_temp <= max_temp:
            # Getting hot - grip starts to drop
            excess = self.tire_temp - optimal_max
            grip_multiplier = max(0.85, 1.0 - (excess / 30.0))
            status = 'WARM'
            note = f"Tire overtemp by {excess:.1f}°C - slight grip loss"
            
        else:
            # Overheating - significant grip loss
            excess = self.tire_temp - max_temp
            grip_multiplier = max(0.6, 0.85 - (excess / 20.0))
            status = 'OVERHEATING'
            note = f"Tire critical overheating - major grip loss"
        
        return {
            'tire_temp': float(self.tire_temp),
            'status': status,
            'grip_multiplier': float(grip_multiplier),
            'grip_percent': float(grip_multiplier * 100),
            'note': note,
            'optimal_range': f"{optimal_min}-{optimal_max}°C"
        }
    
    def get_status(self) -> dict:
        """Get comprehensive tire status"""
        perf = self.get_tire_performance()
        
        peak_temp = max(self.temp_history) if self.temp_history else self.tire_temp
        avg_temp = np.mean(self.temp_history) if self.temp_history else self.tire_temp
        
        return {
            'current_temp': perf['tire_temp'],
            'peak_temp': float(peak_temp),
            'average_temp': float(avg_temp),
            'status': perf['status'],
            'grip_percent': perf['grip_percent'],
            'note': perf['note'],
            'optimal_range': perf['optimal_range']
        }