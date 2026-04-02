"""
Brake Pad Glazing Risk Analysis
================================
Calculate risk of pad surface glazing at high temperatures
"""

import numpy as np

class GlazingRiskAnalyzer:
    """
    Analyze brake pad glazing risk
    
    Glazing occurs when:
    - Pad temperature exceeds critical threshold
    - Sustained high temperature causes resin binding to form glass layer
    - Results in reduced friction and brake fade
    """
    
    # Glazing thresholds by compound
    GLAZING_TEMPS = {
        'soft': {
            'onset_temp': 450,      # Glazing starts (°C)
            'critical_temp': 600,   # Severe glazing (°C)
            'recovery_temp': 300    # Below this, glazing can recover
        },
        'medium': {
            'onset_temp': 550,
            'critical_temp': 700,
            'recovery_temp': 350
        },
        'hard': {
            'onset_temp': 650,
            'critical_temp': 800,
            'recovery_temp': 400
        }
    }
    
    def __init__(self, compound: str = 'medium'):
        """Initialize glazing analyzer"""
        self.compound = compound
        self.thresholds = self.GLAZING_TEMPS.get(compound, self.GLAZING_TEMPS['medium'])
        self.glazing_score = 0.0  # 0-100
        self.time_above_onset = 0.0  # seconds
        self.time_above_critical = 0.0
        self.history = []
        
    def update_glazing_risk(self, pad_temp: float, dt: float) -> float:
        """
        Update glazing risk based on current temperature
        
        Parameters:
        -----------
        pad_temp : float
            Current pad temperature (°C)
        dt : float
            Timestep (s)
        
        Returns:
        --------
        current_risk : float
            Current glazing risk (0-100%)
        """
        onset = self.thresholds['onset_temp']
        critical = self.thresholds['critical_temp']
        recovery = self.thresholds['recovery_temp']
        
        # Track time at high temperatures
        if pad_temp > onset:
            self.time_above_onset += dt
            if pad_temp > critical:
                self.time_above_critical += dt
        
        # Calculate instantaneous risk
        if pad_temp < recovery:
            # Below recovery temp - glazing reduces slowly
            instant_risk = 0.0
            self.glazing_score *= 0.95  # 5% reduction per timestep
        elif pad_temp < onset:
            # Between recovery and onset - stable
            instant_risk = self.glazing_score
        elif pad_temp < critical:
            # Between onset and critical - glazing builds
            excess = pad_temp - onset
            range_span = critical - onset
            instant_risk = (excess / range_span) * 50  # Up to 50%
            self.glazing_score += instant_risk * 0.01  # Gradual buildup
        else:
            # Above critical - severe glazing
            excess = min(pad_temp - critical, 200)  # Cap at +200°C
            instant_risk = 50 + (excess / 200) * 50  # 50-100%
            self.glazing_score += instant_risk * 0.02  # Faster buildup
        
        # Cap glazing score at 100
        self.glazing_score = min(100, self.glazing_score)
        
        self.history.append({
            'time': len(self.history) * dt,
            'temp': pad_temp,
            'risk': self.glazing_score
        })
        
        return self.glazing_score
    
    def get_risk_level(self) -> str:
        """Classify glazing risk level"""
        if self.glazing_score < 20:
            return 'NONE'
        elif self.glazing_score < 40:
            return 'LOW'
        elif self.glazing_score < 60:
            return 'MODERATE'
        elif self.glazing_score < 80:
            return 'HIGH'
        else:
            return 'CRITICAL'
    
    def get_status(self) -> dict:
        """Get current glazing status"""
        risk_level = self.get_risk_level()
        
        # Generate recommendation
        if risk_level == 'NONE':
            recommendation = "No glazing detected. Pad surface in good condition."
        elif risk_level == 'LOW':
            recommendation = "Minor glazing possible. Monitor pad temperature."
        elif risk_level == 'MODERATE':
            recommendation = "Glazing developing. Consider cooling strategy adjustment."
        elif risk_level == 'HIGH':
            recommendation = "Significant glazing likely. Pad replacement recommended."
        else:
            recommendation = "CRITICAL: Severe glazing detected. Immediate pad replacement required!"
        
        return {
            'glazing_risk_percent': float(self.glazing_score),
            'risk_level': risk_level,
            'time_above_onset': float(self.time_above_onset),
            'time_above_critical': float(self.time_above_critical),
            'recommendation': recommendation
        }