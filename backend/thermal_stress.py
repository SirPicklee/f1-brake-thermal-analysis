"""
Thermal Stress Analysis for F1 Brake Disc
==========================================
Calculate mechanical stress from temperature gradients
"""

import numpy as np

class ThermalStressAnalyzer:
    """
    Calculate thermal stress and cracking risk
    
    Theory:
    σ = E * α * ΔT / (1 - ν)
    
    Where:
    - σ = thermal stress (Pa)
    - E = Young's modulus (Pa)
    - α = thermal expansion coefficient (1/K)
    - ΔT = temperature difference (K)
    - ν = Poisson's ratio
    """
    
    # Material properties for stress calculation
    MATERIAL_PROPS = {
        'carbon_carbon': {
            'E': 70e9,           # Young's modulus (Pa) - 70 GPa
            'alpha': 2.0e-6,     # Thermal expansion (1/K)
            'nu': 0.3,           # Poisson's ratio
            'yield_strength': 500e6,  # Yield strength (Pa) - 500 MPa
            'fracture_toughness': 30e6  # Fracture toughness (Pa·m^0.5)
        },
        'carbon_ceramic': {
            'E': 100e9,
            'alpha': 4.0e-6,
            'nu': 0.25,
            'yield_strength': 400e6,
            'fracture_toughness': 25e6
        },
        'steel_ventilated': {
            'E': 200e9,
            'alpha': 12e-6,
            'nu': 0.30,
            'yield_strength': 350e6,
            'fracture_toughness': 50e6
        },
        'ceramic_matrix': {
            'E': 120e9,
            'alpha': 3.0e-6,
            'nu': 0.28,
            'yield_strength': 450e6,
            'fracture_toughness': 35e6
        }
    }
    
    @staticmethod
    def calculate_thermal_stress(temp_field: np.ndarray, material_name: str) -> dict:
        """
        Calculate thermal stress from temperature distribution
        
        Parameters:
        -----------
        temp_field : np.ndarray
            Temperature distribution (°C)
        material_name : str
            Material identifier
        
        Returns:
        --------
        stress_data : dict
            {
                'max_stress_mpa': float,
                'von_mises_mpa': float,
                'safety_factor': float,
                'crack_risk_percent': float
            }
        """
        props = ThermalStressAnalyzer.MATERIAL_PROPS.get(
            material_name, 
            ThermalStressAnalyzer.MATERIAL_PROPS['carbon_carbon']
        )
        
        # Temperature gradient (max difference)
        T_max = np.max(temp_field)
        T_min = np.min(temp_field)
        delta_T = T_max - T_min
        
        # Thermal stress (simplified, assuming constraint)
        # σ = E * α * ΔT / (1 - ν)
        thermal_stress = props['E'] * props['alpha'] * delta_T / (1 - props['nu'])
        
        # Convert to MPa
        stress_mpa = thermal_stress / 1e6
        
        # Von Mises equivalent stress (simplified)
        # For thermal loading, von Mises ≈ thermal stress
        von_mises_mpa = stress_mpa * 0.9  # Slightly lower
        
        # Safety factor
        yield_strength_mpa = props['yield_strength'] / 1e6
        safety_factor = yield_strength_mpa / von_mises_mpa if von_mises_mpa > 0 else 99.9
        
        # Crack risk (inverse of safety factor)
        # Risk = 100% when stress equals yield strength
        crack_risk_percent = min(100, (von_mises_mpa / yield_strength_mpa) * 100)
        
        return {
            'max_stress_mpa': float(stress_mpa),
            'von_mises_mpa': float(von_mises_mpa),
            'safety_factor': float(max(0.1, min(safety_factor, 99.9))),
            'crack_risk_percent': float(crack_risk_percent)
        }
    
    @staticmethod
    def assess_cracking_risk(stress_data: dict) -> str:
        """
        Assess cracking risk level
        
        Returns:
        --------
        risk_level : str
            'LOW', 'MEDIUM', 'HIGH', 'CRITICAL'
        """
        risk = stress_data['crack_risk_percent']
        
        if risk < 20:
            return 'LOW'
        elif risk < 50:
            return 'MEDIUM'
        elif risk < 80:
            return 'HIGH'
        else:
            return 'CRITICAL'