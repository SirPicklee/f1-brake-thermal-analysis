"""
F1 Brake Disc Material Library
================================
Real material properties for different brake disc types
"""

class BrakeDiscMaterial:
    """Base class for brake disc materials"""
    
    def __init__(self, name: str, properties: dict):
        self.name = name
        self.k = properties['k']              # Thermal conductivity (W/m·K)
        self.rho = properties['rho']          # Density (kg/m³)
        self.cp = properties['cp']            # Specific heat (J/kg·K)
        self.emissivity = properties['emissivity']
        self.max_temp = properties['max_temp']  # Maximum operating temp (°C)
        self.friction_coeff = properties['friction_coeff']  # Brake pad friction
        
    def get_properties(self) -> dict:
        """Return all material properties as dictionary"""
        return {
            'k': self.k,
            'rho': self.rho,
            'cp': self.cp,
            'emissivity': self.emissivity
        }
    
    def __str__(self):
        return (f"{self.name}\n"
                f"  Thermal Conductivity: {self.k} W/m·K\n"
                f"  Density: {self.rho} kg/m³\n"
                f"  Specific Heat: {self.cp} J/kg·K\n"
                f"  Max Temp: {self.max_temp}°C\n"
                f"  Friction Coefficient: {self.friction_coeff}")
    
    
    def get_friction_at_temp(self, temperature: float) -> float:
        """
        Calculate friction coefficient at given temperature.
        Friction degrades at high temperatures (brake fade).
        """
        base_friction = self.friction_coeff
        
        if temperature < 400:
            return base_friction
        elif temperature < 700:
            fade_factor = 1.0 - 0.2 * (temperature - 400) / 300
            return base_friction * fade_factor
        else:
            fade_factor = 0.8 - 0.2 * min((temperature - 700) / 300, 1.0)
            return base_friction * max(fade_factor, 0.4)


# Material Database
MATERIALS = {
    'carbon_carbon': BrakeDiscMaterial(
        name='Carbon-Carbon Composite',
        properties={
            'k': 80.0,           # High thermal conductivity
            'rho': 1800.0,       # Lightweight
            'cp': 1200.0,        # Good heat capacity
            'emissivity': 0.85,  # High emissivity (good radiation)
            'max_temp': 1000.0,  # Can handle extreme heat
            'friction_coeff': 0.45  # Excellent friction
        }
    ),
    
    'carbon_ceramic': BrakeDiscMaterial(
        name='Carbon-Ceramic (SiC)',
        properties={
            'k': 120.0,          # Very high conductivity
            'rho': 2200.0,       # Medium weight
            'cp': 1050.0,        # Medium heat capacity
            'emissivity': 0.90,  # Very high emissivity
            'max_temp': 900.0,   # Slightly lower than C-C
            'friction_coeff': 0.40  # Good friction
        }
    ),
    
    'steel_ventilated': BrakeDiscMaterial(
        name='Steel (Ventilated Cast Iron)',
        properties={
            'k': 50.0,           # Moderate conductivity
            'rho': 7200.0,       # Very heavy
            'cp': 460.0,         # Low heat capacity
            'emissivity': 0.75,  # Lower emissivity
            'max_temp': 650.0,   # Limited by warping/cracking
            'friction_coeff': 0.35  # Decent friction
        }
    ),
    
    'ceramic_matrix': BrakeDiscMaterial(
        name='Advanced Ceramic Matrix Composite',
        properties={
            'k': 100.0,          # Excellent conductivity
            'rho': 2000.0,       # Light-medium weight
            'cp': 1100.0,        # Good heat capacity
            'emissivity': 0.88,  # High emissivity
            'max_temp': 1100.0,  # Highest operating temp
            'friction_coeff': 0.48  # Best friction
        }
    )
}


def get_material(material_name: str) -> BrakeDiscMaterial:
    """
    Get material properties by name
    
    Parameters:
    -----------
    material_name : str
        One of: 'carbon_carbon', 'carbon_ceramic', 'steel_ventilated', 'ceramic_matrix'
    
    Returns:
    --------
    BrakeDiscMaterial object
    """
    if material_name not in MATERIALS:
        available = ', '.join(MATERIALS.keys())
        raise ValueError(f"Material '{material_name}' not found. Available: {available}")
    
    return MATERIALS[material_name]


def list_materials():
    """Print all available materials"""
    print("Available Brake Disc Materials:")
    print("=" * 60)
    for name, material in MATERIALS.items():
        print(f"\n{name.upper()}:")
        print(material)
    print("\n" + "=" * 60)


# Test
if __name__ == "__main__":
    list_materials()
    
    print("\n\nTesting Carbon-Carbon:")
    cc = get_material('carbon_carbon')
    print(cc.get_properties())