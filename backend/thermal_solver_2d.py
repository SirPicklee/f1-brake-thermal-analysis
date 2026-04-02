"""
2D Thermal Solver for F1 Brake Disc
====================================
Radial + Angular temperature distribution
"""

import numpy as np
from scipy.sparse import diags, lil_matrix
from scipy.sparse.linalg import spsolve

class BrakeDiscThermalSolver2D:
    """
    2D (r, θ) transient heat conduction solver
    """
    
    def __init__(self, geometry: dict, material: dict, 
                 n_radial: int = 30, n_angular: int = 36):
        """
        Initialize 2D solver
        
        Parameters:
        -----------
        n_radial : int
            Number of radial nodes (30 = faster)
        n_angular : int
            Number of angular nodes (36 = 10° spacing)
        """
        self.geometry = geometry
        self.material = material
        self.n_r = n_radial
        self.n_theta = n_angular
        
        # Radial grid
        self.r = np.linspace(geometry['inner_radius'], 
                             geometry['outer_radius'], n_radial)
        self.dr = self.r[1] - self.r[0]
        
        # Angular grid (0 to 2π)
        self.theta = np.linspace(0, 2*np.pi, n_angular, endpoint=False)
        self.dtheta = self.theta[1] - self.theta[0]
        
        # 2D temperature field (radial x angular)
        self.T = np.ones((n_radial, n_angular)) * 20.0
        
        # 2D temperature field (radial x angular)
        self.T = np.ones((n_radial, n_angular)) * 20.0
        self.T_max = np.ones((n_radial, n_angular)) * 20.0  # Track peak temps
        
        self.current_time = 0.0
        self.current_avg_temp = 20.0
        
    def get_hotspot(self):
        """Find hottest location (r, θ, T)"""
        max_idx = np.unravel_index(np.argmax(self.T), self.T.shape)
        r_hot = self.r[max_idx[0]]
        theta_hot = self.theta[max_idx[1]]
        T_hot = self.T[max_idx]
        return r_hot, theta_hot, T_hot
    
    def solve_timestep_2d(self, dt: float, braking_power: float,
                         velocity: float, cooling_efficiency: float = 3.0,
                         is_wet: bool = False):
        """
        Solve one timestep in 2D
        Simplified: average convection/radiation, focused heat generation
        """
        # Thermal properties
        alpha = self.material['k'] / (self.material['rho'] * self.material['cp'])
        
        # Disc rotation (angular velocity from vehicle speed)
        # ω = v / r_eff (rad/s)
        r_eff = (self.geometry['inner_radius'] + self.geometry['outer_radius']) / 2
        omega = velocity / r_eff if r_eff > 0 else 0  # rad/s
        
        # Angular shift per timestep
        theta_shift = omega * dt  # radians
        n_shift = int(theta_shift / self.dtheta)  # number of grid cells to shift
        
        # Heat generation (concentrated at brake pad location - θ ≈ 0)
        Q_gen = np.zeros_like(self.T)
        pad_angle_width = np.pi / 6  # 30° pad width
        pad_mask = (np.abs(self.theta) < pad_angle_width)
        
        # Radial mask (contact zone)
        contact_r = 0.15  # 150mm radius
        r_mask = (self.r > contact_r - 0.025) & (self.r < contact_r + 0.025)
        
        # Apply heat only in contact zone
        for i, r_in_contact in enumerate(r_mask):
            if r_in_contact:
                denominator = self.dr * self.dtheta * self.geometry['thickness'] * self.r[i] * np.sum(pad_mask)
                if denominator > 0:  # Safety check
                    Q_gen[i, pad_mask] = braking_power / denominator
        
        # Simplified cooling (average over surface)
        avg_temp = np.mean(self.T)
        wet_mult = 10.0 if is_wet else 1.0
        h_eff = 200 * cooling_efficiency * wet_mult  # Simplified convection coefficient
        
        Q_conv = h_eff * 2 / self.geometry['thickness'] * (self.T - 20.0)
        
        # Radiation (simplified)
        sigma = 5.67e-8
        T_K = self.T + 273.15
        Q_rad = self.material['emissivity'] * sigma * 2 / self.geometry['thickness'] * \
                (T_K**4 - 293.15**4)
        
        # Update temperature (explicit scheme for simplicity)
        # Radial diffusion
        T_new = self.T.copy()
        
        # Boundary conditions
        T_new[0, :] = self.T[0, :]  # Inner boundary
        T_new[-1, :] = self.T[-1, :]  # Outer boundary
        
        for i in range(1, self.n_r - 1):
            for j in range(self.n_theta):
                # Radial derivative
                d2T_dr2 = (self.T[i+1, j] - 2*self.T[i, j] + self.T[i-1, j]) / self.dr**2
                
                # Angular derivative (periodic boundary)
                j_next = (j + 1) % self.n_theta
                j_prev = (j - 1) % self.n_theta
                d2T_dtheta2 = (self.T[i, j_next] - 2*self.T[i, j] + self.T[i, j_prev]) / \
                              (self.r[i]**2 * self.dtheta**2)
                
                # Heat equation
                Q_net = Q_gen[i, j] - Q_conv[i, j] - Q_rad[i, j]
                
                T_new[i, j] = self.T[i, j] + dt * (alpha * (d2T_dr2 + d2T_dtheta2) + 
                                                   Q_net / (self.material['rho'] * self.material['cp']))
        
        self.T = T_new
        
        # Clean NaN values
        self.T = np.nan_to_num(self.T, nan=20.0, posinf=1000.0, neginf=20.0)
        
        # Clamp temperatures to realistic range
        self.T = np.clip(self.T, 20.0, 2000.0)
        
        self.current_time += dt
        self.current_avg_temp = float(np.mean(self.T))
        
        # Clamp temperatures to realistic range
        self.T = np.clip(self.T, 20.0, 2000.0)
        
        # Update peak temperatures
        self.T_max = np.maximum(self.T_max, self.T)
        
        # Rotate temperature field (disc rotation)
        if n_shift > 0:
            self.T = np.roll(self.T, n_shift, axis=1)  # Shift along angular axis
            self.T_max = np.roll(self.T_max, n_shift, axis=1)
        
        self.current_time += dt
        self.current_avg_temp = float(np.mean(self.T))
        
        return self.T