"""
Internal Cooling Channels for F1 Brake Disc
============================================
Models airflow through internal ventilation channels
"""

import numpy as np

class CoolingChannelConfig:
    """Configuration for internal cooling channels"""
    
    CONFIGS = {
        'none': {
            'name': 'No Internal Channels',
            'n_channels': 0,
            'channel_width': 0,
            'cooling_multiplier': 1.0
        },
        'basic': {
            'name': 'Basic Radial (12 channels)',
            'n_channels': 12,
            'channel_width': 0.01,  # 10mm
            'cooling_multiplier': 1.5
        },
        'advanced': {
            'name': 'Advanced Curved (24 channels)',
            'n_channels': 24,
            'channel_width': 0.008,  # 8mm
            'cooling_multiplier': 2.0
        },
        'extreme': {
            'name': 'Extreme Cross-Drilled (36 channels)',
            'n_channels': 36,
            'channel_width': 0.006,  # 6mm
            'cooling_multiplier': 2.5
        }
    }
    
    @staticmethod
    def get_config(config_name: str) -> dict:
        """Get channel configuration"""
        if config_name not in CoolingChannelConfig.CONFIGS:
            return CoolingChannelConfig.CONFIGS['none']
        return CoolingChannelConfig.CONFIGS[config_name]
    
    @staticmethod
    def calculate_channel_cooling(config_name: str, velocity: float, 
                                  base_convection: float) -> float:
        """
        Calculate enhanced cooling from internal channels
        
        Parameters:
        -----------
        config_name : str
            Channel configuration
        velocity : float
            Vehicle velocity (m/s)
        base_convection : float
            Base convective heat removal (W/m³)
        
        Returns:
        --------
        enhanced_convection : float
            Enhanced heat removal with channels (W/m³)
        """
        config = CoolingChannelConfig.get_config(config_name)
        
        if config['n_channels'] == 0:
            return base_convection
        
        # Channel flow enhancement
        # More channels + higher velocity = more cooling
        velocity_factor = 1.0 + (velocity / 100.0) * 0.5  # Up to 50% boost at 100 m/s
        channel_factor = config['cooling_multiplier']
        
        # Combined effect
        total_enhancement = velocity_factor * channel_factor
        
        return base_convection * total_enhancement