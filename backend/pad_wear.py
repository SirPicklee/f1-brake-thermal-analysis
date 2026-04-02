"""
Brake Pad Wear Analysis
========================
Calculate pad wear based on temperature, friction, and braking energy
"""

import numpy as np

class PadWearAnalyzer:
    """
    Analyze brake pad wear and remaining life
    
    Wear factors:
    - Temperature (higher temp = faster wear)
    - Friction energy (more braking = more wear)
    - Material type (different compounds wear differently)
    """
    
    # Pad compound properties
    PAD_COMPOUNDS = {
        'soft': {
            'name': 'Soft Compound (High Grip)',
            'base_wear_rate': 0.05,  # mm per 1000 kJ
            'temp_sensitivity': 1.5,  # Wear increases faster with temp
            'optimal_temp_range': (300, 500),
            'friction_boost': 0.15
        },
        'medium': {
            'name': 'Medium Compound (Balanced)',
            'base_wear_rate': 0.03,
            'temp_sensitivity': 1.0,
            'optimal_temp_range': (400, 700),
            'friction_boost': 0.0
        },
        'hard': {
            'name': 'Hard Compound (Long Life)',
            'base_wear_rate': 0.02,
            'temp_sensitivity': 0.7,
            'optimal_temp_range': (500, 800),
            'friction_boost': -0.10
        }
    }
    
    def __init__(self, compound: str = 'medium', initial_thickness: float = 12.0):
        """
        Initialize pad wear tracker
        
        Parameters:
        -----------
        compound : str
            Pad compound type ('soft', 'medium', 'hard')
        initial_thickness : float
            Initial pad thickness (mm)
        """
        self.compound = self.PAD_COMPOUNDS.get(compound, self.PAD_COMPOUNDS['medium'])
        self.initial_thickness = initial_thickness
        self.current_thickness = initial_thickness
        self.total_energy = 0.0  # Total braking energy (kJ)
        self.wear_history = []
        
    def calculate_wear(self, braking_power: float, duration: float, 
                      avg_temp: float) -> float:
        """
        Calculate wear for one braking event
        
        Parameters:
        -----------
        braking_power : float
            Braking power (W)
        duration : float
            Braking duration (s)
        avg_temp : float
            Average pad temperature (°C)
        
        Returns:
        --------
        wear_amount : float
            Wear thickness (mm)
        """
        # Energy dissipated
        energy_kj = (braking_power * duration) / 1000.0
        self.total_energy += energy_kj
        
        # Base wear
        base_wear = self.compound['base_wear_rate'] * (energy_kj / 1000.0)
        
        # Temperature effect
        optimal_min, optimal_max = self.compound['optimal_temp_range']
        
        if avg_temp < optimal_min:
            # Below optimal - reduced wear but also reduced performance
            temp_factor = 0.8
        elif avg_temp > optimal_max:
            # Above optimal - accelerated wear
            excess_temp = avg_temp - optimal_max
            temp_factor = 1.0 + (excess_temp / 200.0) * self.compound['temp_sensitivity']
        else:
            # In optimal range
            temp_factor = 1.0
        
        # Total wear
        wear = base_wear * temp_factor
        self.current_thickness -= wear
        self.wear_history.append({
            'energy': energy_kj,
            'temp': avg_temp,
            'wear': wear,
            'remaining': self.current_thickness
        })
        
        return wear
    
    def get_remaining_life_percent(self) -> float:
        """Calculate remaining pad life as percentage"""
        return (self.current_thickness / self.initial_thickness) * 100.0
    
    def estimate_laps_remaining(self, avg_wear_per_lap: float) -> int:
        """
        Estimate how many more laps before replacement needed
        
        Parameters:
        -----------
        avg_wear_per_lap : float
            Average wear per lap (mm)
        
        Returns:
        --------
        laps : int
            Estimated laps remaining (minimum thickness = 2mm)
        """
        minimum_thickness = 2.0  # Safety minimum
        available_thickness = self.current_thickness - minimum_thickness
        
        if available_thickness <= 0 or avg_wear_per_lap <= 0:
            return 0
        
        return int(available_thickness / avg_wear_per_lap)
    
    def needs_replacement(self) -> bool:
        """Check if pad needs immediate replacement"""
        return self.current_thickness < 3.0  # Replace at 3mm
    
    def get_status(self) -> dict:
        """Get current pad status"""
        life_percent = self.get_remaining_life_percent()
        
        if self.current_thickness < 3.0:
            status = 'CRITICAL'
        elif self.current_thickness < 5.0:
            status = 'LOW'
        elif life_percent < 50:
            status = 'MEDIUM'
        else:
            status = 'GOOD'
        
        return {
            'current_thickness_mm': float(self.current_thickness),
            'life_remaining_percent': float(life_percent),
            'total_energy_kj': float(self.total_energy),
            'status': status,
            'needs_replacement': self.needs_replacement()
        }