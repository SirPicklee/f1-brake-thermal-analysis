"""
Multi-Lap Stint Degradation Analysis
=====================================
Model performance degradation over extended stints
"""

import numpy as np

class StintDegradationAnalyzer:
    """
    Analyze brake and tire degradation over long stints
    
    Degradation factors:
    - Disc surface wear (affects heat transfer)
    - Pad compound degradation (reduced friction)
    - Glazing buildup (progressive)
    - Tire grip loss (temperature + wear)
    """
    
    def __init__(self, initial_disc_condition: float = 100.0,
                 initial_pad_thickness: float = 12.0):
        """
        Initialize stint analyzer
        
        Parameters:
        -----------
        initial_disc_condition : float
            Disc surface quality (100 = new, 0 = worn)
        initial_pad_thickness : float
            Initial pad thickness (mm)
        """
        self.disc_condition = initial_disc_condition
        self.pad_thickness = initial_pad_thickness
        self.lap_history = []
        
    def calculate_lap_degradation(self, lap_number: int, 
                                  base_peak_temp: float,
                                  base_avg_temp: float,
                                  pad_compound: str = 'medium') -> dict:
        """
        Calculate cumulative degradation effect for current lap
        
        Parameters:
        -----------
        lap_number : int
            Current lap number
        base_peak_temp : float
            Peak temperature without degradation (°C)
        base_avg_temp : float
            Average temperature without degradation (°C)
        pad_compound : str
            Pad compound type
        
        Returns:
        --------
        lap_data : dict
            Degradation metrics for this lap
        """
        # Disc surface degradation (thermal cycling damage)
        # Each lap causes micro-cracks and surface roughness
        disc_degradation_per_lap = 0.5  # 0.5% per lap
        self.disc_condition -= disc_degradation_per_lap
        self.disc_condition = max(50, self.disc_condition)  # Minimum 50%
        
        # Disc condition affects heat transfer
        # Worse condition = higher temps (less efficient cooling)
        disc_temp_penalty = (100 - self.disc_condition) / 100.0 * 50  # Up to +50°C
        
        # Pad wear (simplified - actual wear calculated elsewhere)
        wear_per_lap = {'soft': 0.05, 'medium': 0.03, 'hard': 0.02}.get(pad_compound, 0.03)
        self.pad_thickness -= wear_per_lap
        self.pad_thickness = max(2.0, self.pad_thickness)
        
        # Thin pads = worse heat dissipation
        pad_thickness_factor = self.pad_thickness / 12.0
        pad_temp_penalty = (1.0 - pad_thickness_factor) * 30  # Up to +30°C
        
        # Progressive glazing (builds up over stint)
        glazing_factor = min(lap_number / 50.0, 1.0)  # Peaks at lap 50
        glazing_temp_penalty = glazing_factor * 40  # Up to +40°C
        
        # Total temperature increase
        degraded_peak_temp = base_peak_temp + disc_temp_penalty + pad_temp_penalty + glazing_temp_penalty
        degraded_avg_temp = base_avg_temp + (disc_temp_penalty + pad_temp_penalty + glazing_temp_penalty) * 0.7
        
        # Friction degradation
        base_friction = 1.0
        friction_loss = (disc_degradation_per_lap * lap_number / 100.0) + (glazing_factor * 0.15)
        current_friction = max(0.7, base_friction - friction_loss)  # Minimum 70%
        
        lap_data = {
            'lap': lap_number,
            'disc_condition_percent': float(self.disc_condition),
            'pad_thickness_mm': float(self.pad_thickness),
            'peak_temp': float(degraded_peak_temp),
            'avg_temp': float(degraded_avg_temp),
            'friction_multiplier': float(current_friction),
            'glazing_buildup_percent': float(glazing_factor * 100),
            'degradation_total_deg_c': float(disc_temp_penalty + pad_temp_penalty + glazing_temp_penalty)
        }
        
        self.lap_history.append(lap_data)
        
        return lap_data
    
    def predict_stint_length(self, max_temp_limit: float, 
                            base_peak_temp: float) -> dict:
        """
        Predict how many laps before temps become critical
        
        Returns:
        --------
        prediction : dict
            Stint length recommendation
        """
        # Estimate when peak temp will exceed limit
        laps_until_critical = None
        
        for lap in range(1, 101):  # Check up to 100 laps
            temp_increase = (lap * 0.5) + (lap * 0.3) + (min(lap/50, 1.0) * 40)
            predicted_temp = base_peak_temp + temp_increase
            
            if predicted_temp > max_temp_limit:
                laps_until_critical = lap
                break
        
        if laps_until_critical is None:
            laps_until_critical = 100
            recommendation = "Stint can exceed 100 laps safely"
        elif laps_until_critical < 10:
            recommendation = f"CRITICAL: Max {laps_until_critical} laps before overheating"
        elif laps_until_critical < 20:
            recommendation = f"SHORT STINT: {laps_until_critical} laps recommended"
        elif laps_until_critical < 40:
            recommendation = f"MEDIUM STINT: {laps_until_critical} laps optimal"
        else:
            recommendation = f"LONG STINT: {laps_until_critical}+ laps possible"
        
        return {
            'max_safe_laps': laps_until_critical,
            'recommendation': recommendation
        }
    
    def get_stint_summary(self) -> dict:
        """Get summary of entire stint"""
        if not self.lap_history:
            return {}
        
        return {
            'total_laps': len(self.lap_history),
            'final_disc_condition': float(self.disc_condition),
            'final_pad_thickness': float(self.pad_thickness),
            'temp_increase_total': float(self.lap_history[-1]['peak_temp'] - self.lap_history[0]['peak_temp']),
            'friction_loss_percent': float((1.0 - self.lap_history[-1]['friction_multiplier']) * 100),
            'lap_history': self.lap_history
        }