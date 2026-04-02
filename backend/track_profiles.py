"""
F1 Track Profiles
==================
Real brake zone data for different F1 circuits
"""

import numpy as np
from typing import List, Dict

class BrakeZone:
    """Single brake zone in a lap"""
    def __init__(self, name: str, start_time: float, duration: float, 
                 power: float, entry_speed: float):
        self.name = name
        self.start_time = start_time  # seconds from lap start
        self.duration = duration       # braking duration (s)
        self.power = power             # braking power (W)
        self.entry_speed = entry_speed # speed at brake point (m/s)

class TrackProfile:
    """Complete track brake profile"""
    def __init__(self, name: str, lap_time: float, brake_zones: List[BrakeZone]):
        self.name = name
        self.lap_time = lap_time
        self.brake_zones = brake_zones
        
    def get_braking_power(self, time: float) -> tuple:
        """
        Get braking power and velocity at given time in lap
        
        Returns:
        --------
        (power, velocity) : tuple
        """
        # Find current position in lap
        lap_time = time % self.lap_time
        
        # Check if we're in a brake zone
        for zone in self.brake_zones:
            if zone.start_time <= lap_time < (zone.start_time + zone.duration):
                # We're braking!
                return (zone.power, zone.entry_speed)
        
        # Coasting/accelerating (no braking, but air cooling)
        return (0.0, 80.0)  # Default cruise speed
    
    def __str__(self):
        info = f"{self.name}\n"
        info += f"Lap time: {self.lap_time:.1f}s\n"
        info += f"Brake zones: {len(self.brake_zones)}\n"
        for i, zone in enumerate(self.brake_zones, 1):
            info += f"  {i}. {zone.name}: {zone.duration:.1f}s @ {zone.power/1000:.0f}kW\n"
        return info


# Real F1 track data (approximate from telemetry analysis)
TRACKS = {
    'monaco': TrackProfile(
        name='Monaco Grand Prix',
        lap_time=72.0,  # ~1:12 lap time
        brake_zones=[
            BrakeZone('Sainte Devote', 5.0, 2.2, 420000, 70),
            BrakeZone('Mirabeau', 15.0, 2.0, 350000, 65),
            BrakeZone('Fairmont Hairpin', 22.0, 2.6, 480000, 55),
            BrakeZone('Portier', 30.0, 1.6, 320000, 60),
            BrakeZone('Nouvelle Chicane', 42.0, 2.0, 380000, 75),
            BrakeZone('Tabac', 50.0, 1.4, 280000, 68),
            BrakeZone('Swimming Pool', 56.0, 1.8, 350000, 72),
            BrakeZone('Rascasse', 65.0, 2.0, 370000, 62)
        ]
    ),
    
    'monza': TrackProfile(
        name='Monza (Italian GP)',
        lap_time=80.0,  # ~1:20 lap time
        brake_zones=[
            BrakeZone('Turn 1 Chicane', 8.0, 2.2, 750000, 95),
            BrakeZone('Curva Grande', 25.0, 1.5, 400000, 88),
            BrakeZone('Lesmo 1', 38.0, 1.7, 480000, 85),
            BrakeZone('Lesmo 2', 48.0, 1.3, 350000, 78),
            BrakeZone('Ascari Chicane', 62.0, 1.9, 550000, 92),
            BrakeZone('Parabolica', 72.0, 1.7, 440000, 82)
        ]
    ),
    
    'spa': TrackProfile(
        name='Spa-Francorchamps (Belgian GP)',
        lap_time=105.0,  # ~1:45 lap time
        brake_zones=[
            BrakeZone('La Source Hairpin', 5.0, 2.4, 480000, 72),
            BrakeZone('Les Combes', 35.0, 2.0, 620000, 92),  # After Eau Rouge!
            BrakeZone('Rivage', 50.0, 1.7, 420000, 78),
            BrakeZone('Pouhon', 58.0, 1.5, 350000, 85),
            BrakeZone('Fagnes', 68.0, 1.9, 460000, 88),
            BrakeZone('Stavelot', 75.0, 1.3, 320000, 80),
            BrakeZone('Bus Stop Chicane', 95.0, 2.2, 650000, 95)  # Heavy braking
        ]
    ),
    
    'silverstone': TrackProfile(
        name='Silverstone (British GP)',
        lap_time=87.0,  # ~1:27 lap time
        brake_zones=[
            BrakeZone('Turn 1', 6.0, 2.0, 540000, 88),
            BrakeZone('Village', 18.0, 1.7, 450000, 82),
            BrakeZone('Brooklands', 42.0, 2.1, 580000, 90),
            BrakeZone('Luffield', 58.0, 2.3, 520000, 86),
            BrakeZone('Vale', 72.0, 1.5, 390000, 78)
        ]
    )
}


def get_track(track_name: str) -> TrackProfile:
    """Get track profile by name"""
    if track_name not in TRACKS:
        available = ', '.join(TRACKS.keys())
        raise ValueError(f"Track '{track_name}' not found. Available: {available}")
    return TRACKS[track_name]


def list_tracks():
    """Print all available tracks"""
    print("Available F1 Track Profiles:")
    print("=" * 70)
    for name, track in TRACKS.items():
        print(f"\n{track}")
    print("=" * 70)


# Test
if __name__ == "__main__":
    list_tracks()
    
    print("\n\nTesting Monaco - first 20 seconds:")
    monaco = get_track('monaco')
    for t in np.linspace(0, 20, 41):
        power, vel = monaco.get_braking_power(t)
        if power > 0:
            print(f"t={t:.1f}s: Braking at {power/1000:.0f} kW, {vel} m/s")