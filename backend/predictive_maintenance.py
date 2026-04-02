"""
Predictive Maintenance System
==============================
Predict component replacement timing and remaining life
"""

import numpy as np
from typing import Dict, List

class PredictiveMaintenanceAnalyzer:
    """
    Predict brake component replacement needs
    
    Monitors:
    - Pad thickness degradation
    - Disc surface condition
    - Thermal stress accumulation
    - Performance degradation
    """
    
    @staticmethod
    def analyze_component_health(current_thickness: float,
                                 wear_rate: float,
                                 disc_condition: float,
                                 thermal_cycles: int,
                                 glazing_risk: float) -> dict:
        """
        Analyze current health of brake components
        
        Parameters:
        -----------
        current_thickness : float
            Current pad thickness (mm)
        wear_rate : float
            Wear rate (mm/lap)
        disc_condition : float
            Disc surface quality (%)
        thermal_cycles : int
            Number of heat cycles experienced
        glazing_risk : float
            Glazing buildup (%)
        
        Returns:
        --------
        health_report : dict
            Component health assessment
        """
        # Pad health
        pad_life_remaining = (current_thickness - 2.0) / 10.0 * 100  # % of original life
        pad_life_remaining = max(0, min(100, pad_life_remaining))
        
        if current_thickness < 3.0:
            pad_status = 'CRITICAL'
            pad_action = 'REPLACE IMMEDIATELY'
        elif current_thickness < 5.0:
            pad_status = 'WARNING'
            pad_action = 'Replace within 5 laps'
        elif pad_life_remaining < 30:
            pad_status = 'MONITOR'
            pad_action = 'Plan replacement soon'
        else:
            pad_status = 'HEALTHY'
            pad_action = 'No action needed'
        
        # Disc health
        if disc_condition < 50:
            disc_status = 'CRITICAL'
            disc_action = 'REPLACE IMMEDIATELY'
        elif disc_condition < 65:
            disc_status = 'WARNING'
            disc_action = 'Replace within 10 laps'
        elif disc_condition < 80:
            disc_status = 'MONITOR'
            disc_action = 'Inspect and plan replacement'
        else:
            disc_status = 'HEALTHY'
            disc_action = 'No action needed'
        
        # Glazing assessment
        if glazing_risk > 80:
            glazing_status = 'CRITICAL'
            glazing_action = 'Resurface pads immediately'
        elif glazing_risk > 60:
            glazing_status = 'WARNING'
            glazing_action = 'Resurface pads soon'
        elif glazing_risk > 40:
            glazing_status = 'MONITOR'
            glazing_action = 'Monitor glazing buildup'
        else:
            glazing_status = 'HEALTHY'
            glazing_action = 'No action needed'
        
        # Thermal stress (based on cycles)
        # Each cycle causes micro-damage
        thermal_damage = min(100, (thermal_cycles / 1000.0) * 100)
        
        if thermal_damage > 80:
            thermal_status = 'CRITICAL'
            thermal_action = 'Inspect for cracks'
        elif thermal_damage > 60:
            thermal_status = 'WARNING'
            thermal_action = 'Schedule inspection'
        elif thermal_damage > 40:
            thermal_status = 'MONITOR'
            thermal_action = 'Monitor for cracks'
        else:
            thermal_status = 'HEALTHY'
            thermal_action = 'No action needed'
        
        # Overall health (worst component)
        statuses = [pad_status, disc_status, glazing_status, thermal_status]
        if 'CRITICAL' in statuses:
            overall_status = 'CRITICAL'
        elif 'WARNING' in statuses:
            overall_status = 'WARNING'
        elif 'MONITOR' in statuses:
            overall_status = 'MONITOR'
        else:
            overall_status = 'HEALTHY'
        
        return {
            'overall_status': overall_status,
            'pad': {
                'status': pad_status,
                'life_remaining_percent': float(pad_life_remaining),
                'action': pad_action,
                'current_thickness_mm': float(current_thickness)
            },
            'disc': {
                'status': disc_status,
                'condition_percent': float(disc_condition),
                'action': disc_action
            },
            'glazing': {
                'status': glazing_status,
                'risk_percent': float(glazing_risk),
                'action': glazing_action
            },
            'thermal_stress': {
                'status': thermal_status,
                'damage_percent': float(thermal_damage),
                'cycles': thermal_cycles,
                'action': thermal_action
            }
        }
    
    @staticmethod
    def predict_replacement_timing(wear_rate: float,
                                   current_thickness: float,
                                   laps_per_session: int = 50) -> dict:
        """
        Predict when components need replacement
        
        Returns:
        --------
        prediction : dict
            Replacement timing predictions
        """
        # Calculate laps until replacement needed
        min_thickness = 2.0
        usable_thickness = current_thickness - min_thickness
        
        if wear_rate > 0:
            laps_remaining = int(usable_thickness / wear_rate)
        else:
            laps_remaining = 9999
        
        sessions_remaining = int(laps_remaining / laps_per_session)
        
        # Generate timeline
        milestones = []
        
        if laps_remaining < 10:
            milestones.append({
                'laps': laps_remaining,
                'message': '🔴 URGENT: Replace within next session',
                'severity': 'CRITICAL'
            })
        elif laps_remaining < 25:
            milestones.append({
                'laps': laps_remaining,
                'message': '⚠️ Replace within 1-2 sessions',
                'severity': 'WARNING'
            })
        elif laps_remaining < 50:
            milestones.append({
                'laps': laps_remaining,
                'message': '📋 Plan replacement within 3-4 sessions',
                'severity': 'MONITOR'
            })
        else:
            milestones.append({
                'laps': laps_remaining,
                'message': f'✅ Components healthy for {sessions_remaining}+ sessions',
                'severity': 'HEALTHY'
            })
        
        # 50% life milestone
        half_life = int(laps_remaining / 2)
        if half_life > 10:
            milestones.append({
                'laps': half_life,
                'message': f'50% life remaining at {half_life} laps',
                'severity': 'INFO'
            })
        
        # 25% life milestone
        quarter_life = int(laps_remaining / 4)
        if quarter_life > 5:
            milestones.append({
                'laps': quarter_life,
                'message': f'25% life remaining at {quarter_life} laps - prepare replacement',
                'severity': 'INFO'
            })
        
        return {
            'laps_remaining': laps_remaining,
            'sessions_remaining': sessions_remaining,
            'milestones': milestones
        }