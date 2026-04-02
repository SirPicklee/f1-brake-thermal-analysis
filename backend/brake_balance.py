"""
Brake Balance Optimizer
=======================
Optimize front/rear brake distribution for maximum performance
"""

import numpy as np

class BrakeBalanceOptimizer:
    """
    Optimize brake balance between front and rear axles
    
    Theory:
    - Front brakes: 60-75% of total braking (weight transfer forward)
    - Rear brakes: 25-40% of total braking
    - Balance affects: stopping distance, stability, tire wear
    """
    
    @staticmethod
    def calculate_optimal_balance(track_type: str, weather: str = 'dry') -> dict:
        """
        Calculate optimal brake balance for given conditions
        
        Parameters:
        -----------
        track_type : str
            Track characteristic ('high_speed', 'technical', 'balanced')
        weather : str
            Weather condition ('dry', 'wet')
        
        Returns:
        --------
        balance : dict
            {
                'front_percent': float,
                'rear_percent': float,
                'bias': str,
                'recommendation': str
            }
        """
        # Base balance (dry, balanced track)
        base_front = 65.0
        base_rear = 35.0
        
        # Track adjustments
        if track_type == 'high_speed':
            # High-speed tracks (Monza, Spa): more rear brake for stability
            base_front -= 3
            base_rear += 3
            track_note = "High-speed: Increased rear for stability"
        elif track_type == 'technical':
            # Technical tracks (Monaco, Singapore): more front for rotation
            base_front += 5
            base_rear -= 5
            track_note = "Technical: Increased front for rotation"
        else:
            track_note = "Balanced track: Standard distribution"
        
        # Weather adjustments
        if weather == 'wet':
            # Wet: more rear to prevent front lock-up
            base_front -= 5
            base_rear += 5
            weather_note = "Wet conditions: Reduced front to prevent lock-up"
        else:
            weather_note = "Dry conditions"
        
        # Determine bias
        if base_front > 67:
            bias = "Front-biased"
        elif base_front < 63:
            bias = "Rear-biased"
        else:
            bias = "Balanced"
        
        recommendation = f"{track_note}. {weather_note}."
        
        return {
            'front_percent': float(base_front),
            'rear_percent': float(base_rear),
            'bias': bias,
            'recommendation': recommendation
        }
    
    @staticmethod
    def simulate_with_balance(front_percent: float, rear_percent: float,
                             base_temp_front: float, base_temp_rear: float) -> dict:
        """
        Simulate temperature difference with brake balance
        
        More brake bias = higher temperature on that axle
        
        Parameters:
        -----------
        front_percent : float
            Front brake percentage (0-100)
        rear_percent : float
            Rear brake percentage (0-100)
        base_temp_front : float
            Base front disc temperature (°C)
        base_temp_rear : float
            Base rear disc temperature (°C)
        
        Returns:
        --------
        temps : dict
            Adjusted temperatures for front/rear
        """
        # Temperature scales with brake load
        # Standard balance: 65/35
        standard_front = 65.0
        standard_rear = 35.0
        
        # Calculate scaling factors
        front_factor = front_percent / standard_front
        rear_factor = rear_percent / standard_rear
        
        # Adjust temperatures
        adjusted_front = base_temp_front * front_factor
        adjusted_rear = base_temp_rear * rear_factor
        
        return {
            'front_temp': float(adjusted_front),
            'rear_temp': float(adjusted_rear),
            'temp_difference': float(abs(adjusted_front - adjusted_rear))
        }
    
    @staticmethod
    def assess_balance_risk(front_percent: float, rear_percent: float) -> dict:
        """
        Assess risks of current brake balance
        
        Returns:
        --------
        risk_assessment : dict
        """
        risks = []
        
        if front_percent > 75:
            risks.append("⚠️ Excessive front bias: Risk of front tire lock-up and understeer")
        elif front_percent < 55:
            risks.append("⚠️ Insufficient front bias: Risk of rear lock-up and oversteer")
        
        if rear_percent > 45:
            risks.append("⚠️ Excessive rear bias: Instability under braking")
        elif rear_percent < 25:
            risks.append("⚠️ Insufficient rear brake: Underutilized rear tires")
        
        if not risks:
            risks.append("✅ Brake balance within safe limits")
        
        return {
            'risks': risks,
            'is_safe': len(risks) == 1 and risks[0].startswith("✅")
        }