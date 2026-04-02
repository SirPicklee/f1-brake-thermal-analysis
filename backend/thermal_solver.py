"""
F1 Brake Disc Thermal Analysis - Core Solver
=============================================
Author: [Senin adın]
Description: Finite Element Method solver for transient heat conduction
             in F1 brake disc systems with realistic physics models.
"""

import numpy as np
from scipy.sparse import diags
from scipy.sparse.linalg import spsolve
from typing import Tuple, Optional
from material_lib import get_material, MATERIALS
from material_lib import get_material, MATERIALS
from cooling_channels import CoolingChannelConfig


class BrakeDiscThermalSolver:
    """
    1D/2D transient heat conduction solver for brake disc analysis.
    
    Solves: ρ*cp*∂T/∂t = ∇·(k∇T) + Q_gen - Q_conv - Q_rad
    """
    
    def __init__(self, geometry: dict, material: dict, n_nodes: int = 100):
        """
        Initialize the thermal solver.
        
        Parameters:
        -----------
        geometry : dict
            {'inner_radius': float, 'outer_radius': float, 'thickness': float} [meters]
        material : dict
            {'k': float, 'rho': float, 'cp': float, 'emissivity': float}
        n_nodes : int
            Number of spatial nodes for discretization
        """
        self.geometry = geometry
        self.material = material
        self.n_nodes = n_nodes
        
        # Create spatial grid (radial direction)
        self.r = np.linspace(
            geometry['inner_radius'], 
            geometry['outer_radius'], 
            n_nodes
        )
        self.dr = self.r[1] - self.r[0]
        
        # Initialize temperature field (°C)
        self.T = np.ones(n_nodes) * 20.0  # Ambient temperature
        
        # Time integration
        self.dt = None
        self.current_time = 0.0
        self.current_time = 0.0
        self.current_avg_temp = 20.0
        
    def calculate_heat_generation(self, braking_power: float, 
                                   contact_radius: float) -> np.ndarray:
        """
        Calculate heat generation from braking (W/m³).
        
        Real F1 physics: 
        - Brake power: 500-2500 kW during heavy braking
        - Contact area: pad typically 40-50 cm²
        - Heat flux: 5-15 MW/m²
        """
        Q = np.zeros(self.n_nodes)
        
        # Contact zone: where brake pad touches disc
        pad_width = 0.025  # 25mm pad width (realistic)
        contact_mask = (self.r >= contact_radius - pad_width/2) & \
                       (self.r <= contact_radius + pad_width/2)
        
        # Volume of contact zone (annular ring)
        r_inner = contact_radius - pad_width/2
        r_outer = contact_radius + pad_width/2
        contact_area = np.pi * (r_outer**2 - r_inner**2)
        contact_volume = contact_area * self.geometry['thickness']
        
        # Distribute power only in contact zone
        if contact_volume > 0:
            Q[contact_mask] = braking_power / contact_volume
        
        return Q
    
    def calculate_convection(self, T_field: np.ndarray, 
                            velocity: float, T_ambient: float = 20.0,
                            cooling_efficiency: float = 3.0,
                            is_wet: bool = False) -> np.ndarray:
                                            
        """
        Calculate convective heat loss with temperature-dependent enhancement.
        
        At high temperatures, airflow becomes more turbulent and effective.
        """
        # Air properties (temperature-dependent)
        T_film = (np.mean(T_field) + T_ambient) / 2  # Average film temperature
        nu_air = 1.5e-5 * (1 + 0.0005 * (T_film - 20))  # viscosity increases with T
        k_air = 0.026 * (1 + 0.0008 * (T_film - 20))    # conductivity increases with T
        Pr = 0.7
        
        # Angular velocity
        r_mean = np.mean(self.r)
        omega = velocity / r_mean if r_mean > 0 else 0
        
        # Reynolds number
        Re = omega * r_mean**2 / nu_air
        
        # Nusselt number with turbulence enhancement at high temperature
        Nu_base = 0.0296 * Re**0.8 * Pr**0.33 if Re > 0 else 1.0
        
        # Temperature-dependent cooling boost (turbulence increases at high T)
        T_boost = 1.0 + 0.001 * np.maximum(T_field - 400, 0)  # Boost above 400°C
        
        # Wet conditions: water cooling is ~10x more effective
        wet_multiplier = 10.0 if is_wet else 1.0
        
        # Apply cooling duct enhancement
        Nu = Nu_base * cooling_efficiency * T_boost * wet_multiplier
        
        # Heat transfer coefficient
        h = Nu * k_air / (2 * r_mean)
        
        # Convective heat flux per unit volume
        surface_to_volume = 2 / self.geometry['thickness']
        
        Q_conv = h * surface_to_volume * (T_field - T_ambient)
        
        return Q_conv
    
    def calculate_radiation(self, T_field: np.ndarray, 
                           T_ambient: float = 20.0,
                           view_factor: float = 0.8) -> np.ndarray:
        """
        Calculate radiative heat loss with realistic view factors.
        
        Parameters:
        -----------
        view_factor : float
            Geometric view factor (0-1)
            0.8 = typical for brake disc (partially blocked by caliper/wheel)
        """
        sigma = 5.67e-8  # Stefan-Boltzmann constant
        
        # Convert to Kelvin
        T_K = T_field + 273.15
        T_amb_K = T_ambient + 273.15
        
        # Surface to volume ratio
        surface_to_volume = 2 / self.geometry['thickness']
        
        # Radiation with view factor
        Q_rad = self.material['emissivity'] * view_factor * sigma * \
                surface_to_volume * (T_K**4 - T_amb_K**4)
        
        return Q_rad
    
    def solve_timestep(self, dt: float, braking_power: float, 
                  velocity: float, cooling_efficiency: float = 3.0,
                  is_wet: bool = False, 
                  channel_config: str = 'none') -> np.ndarray:
        """
        Solve one timestep using implicit finite difference method.
        
        Returns:
        --------
        T_new : np.ndarray
            Updated temperature field
        """
        self.dt = dt
        
        # Thermal diffusivity
        alpha = self.material['k'] / (self.material['rho'] * self.material['cp'])
        
        # Build coefficient matrix (implicit scheme)
        r_factor = alpha * dt / self.dr**2
        
        # Tridiagonal matrix
        main_diag = np.ones(self.n_nodes) * (1 + 2*r_factor)
        off_diag = -r_factor * np.ones(self.n_nodes - 1)
        
        A = diags([off_diag, main_diag, off_diag], [-1, 0, 1], 
                  format='csr', shape=(self.n_nodes, self.n_nodes))
        
        # Heat sources/sinks
        Q_gen = self.calculate_heat_generation(braking_power, 
                                               contact_radius=0.15)  # typical F1
        Q_conv = self.calculate_convection(self.T, velocity, 
                                          cooling_efficiency=cooling_efficiency,
                                          is_wet=is_wet)
        
        # Internal channel cooling enhancement
        Q_conv_enhanced = CoolingChannelConfig.calculate_channel_cooling(
            channel_config, velocity, Q_conv
        )
        
        Q_rad = self.calculate_radiation(self.T, view_factor=0.8)
        
        # Right-hand side
        Q_net = Q_gen - Q_conv_enhanced - Q_rad
        b = self.T + dt / (self.material['rho'] * self.material['cp']) * Q_net
        
        # Boundary conditions (adiabatic at inner/outer edges)
        A = A.tolil()  # Convert to lil for easier modification
        A[0, 1] = -2*r_factor
        A[-1, -2] = -2*r_factor
        A = A.tocsr()  # Convert back to csr for solving
        
        # Solve
        self.T = spsolve(A, b)
        self.current_time += dt
        self.T = spsolve(A, b)
        self.current_time += dt
        
        # Track average temperature for fade
        self.current_avg_temp = float(np.mean(self.T))
        
        return self.T
        


# Test the solver
if __name__ == "__main__":
    # F1 brake disc geometry (approximate)
    geometry = {
        'inner_radius': 0.140,  # 140mm inner
        'outer_radius': 0.165,  # 330mm diameter outer (165mm radius)
        'thickness': 0.028      # 28mm thick
    }
    
    # Carbon-Carbon composite material properties
    material = {
        'k': 80.0,           # W/m·K (thermal conductivity)
        'rho': 1800.0,       # kg/m³ (density)
        'cp': 1200.0,        # J/kg·K (specific heat)
        'emissivity': 0.85   # radiative emissivity
    }
    
    # Initialize solver
    solver = BrakeDiscThermalSolver(geometry, material, n_nodes=50)
    
    print("F1 Brake Disc Thermal Simulation")
    print("=" * 50)
    print(f"Disc: {geometry['outer_radius']*2000:.0f}mm diameter x {geometry['thickness']*1000:.0f}mm thick")
    print(f"Material: Carbon-Carbon composite")
    print(f"Advanced physics: Temperature-dependent cooling")
    print()
    
    # Simulate 5 seconds of heavy braking with cooling
    for i in range(100):
        T = solver.solve_timestep(dt=0.05, braking_power=500000, velocity=80.0, 
                                 cooling_efficiency=15.0)
        
        if i % 20 == 0:
            print(f"Time: {solver.current_time:.2f}s | Max Temp: {np.max(T):.1f}°C | Avg Temp: {np.mean(T):.1f}°C")
    
    print()
    print(f"Final peak temperature: {np.max(T):.1f}°C")