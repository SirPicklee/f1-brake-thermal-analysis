"""
Track Visualization Data
========================
Provide track layouts and visualization coordinates for F1 circuits
"""

import numpy as np

class TrackVisualization:
    """
    Track layout data for visualization
    
    Simplified track geometries with brake zones highlighted
    """
    
    TRACK_LAYOUTS = {
        'monaco': {
            'name': 'Monaco Grand Prix',
            'path': [
                # Format: (x, y, sector_type)
                # sector_type: 'straight', 'corner', 'brake_zone'
                (100, 200, 'straight'),
                (150, 200, 'brake_zone'),  # Turn 1 - Sainte Devote
                (200, 250, 'corner'),
                (250, 300, 'straight'),
                (300, 320, 'brake_zone'),  # Massenet
                (350, 340, 'corner'),
                (400, 350, 'straight'),
                (450, 370, 'brake_zone'),  # Casino Square
                (500, 350, 'corner'),
                (550, 320, 'straight'),
                (600, 300, 'brake_zone'),  # Mirabeau
                (650, 250, 'corner'),
                (700, 200, 'straight'),
                (700, 150, 'brake_zone'),  # Loews
                (650, 100, 'corner'),
                (600, 80, 'straight'),
                (550, 70, 'brake_zone'),   # Portier
                (500, 80, 'corner'),
                (450, 100, 'straight'),
                (400, 120, 'brake_zone'),  # Tabac
                (350, 150, 'corner'),
                (300, 170, 'straight'),
                (250, 180, 'brake_zone'),  # Piscine
                (200, 190, 'corner'),
                (150, 195, 'straight'),
                (100, 200, 'straight')     # Start/Finish
            ],
            'center': (400, 200),
            'scale': 1.0
        },
        'monza': {
            'name': 'Monza (Italian GP)',
            'path': [
                (100, 300, 'straight'),
                (200, 300, 'straight'),
                (300, 300, 'brake_zone'),  # Turn 1 - Variante del Rettifilo
                (400, 250, 'corner'),
                (450, 200, 'straight'),
                (500, 150, 'brake_zone'),  # Curva Grande
                (550, 120, 'corner'),
                (600, 100, 'straight'),
                (650, 100, 'brake_zone'),  # Variante della Roggia
                (700, 150, 'corner'),
                (700, 200, 'straight'),
                (700, 250, 'brake_zone'),  # Lesmo 1
                (650, 300, 'corner'),
                (600, 320, 'straight'),
                (550, 340, 'brake_zone'),  # Ascari
                (500, 360, 'corner'),
                (450, 350, 'straight'),
                (400, 340, 'brake_zone'),  # Parabolica
                (350, 320, 'corner'),
                (300, 310, 'straight'),
                (200, 305, 'straight'),
                (100, 300, 'straight')     # Start/Finish
            ],
            'center': (400, 230),
            'scale': 1.0
        },
        'spa': {
            'name': 'Spa-Francorchamps',
            'path': [
                (100, 250, 'straight'),
                (200, 240, 'brake_zone'),  # La Source
                (250, 200, 'corner'),
                (280, 150, 'straight'),
                (300, 100, 'brake_zone'),  # Eau Rouge
                (350, 80, 'corner'),
                (400, 70, 'straight'),
                (500, 70, 'straight'),
                (600, 80, 'brake_zone'),   # Les Combes
                (650, 120, 'corner'),
                (680, 170, 'straight'),
                (700, 220, 'brake_zone'),  # Bruxelles
                (700, 270, 'corner'),
                (680, 320, 'straight'),
                (650, 360, 'brake_zone'),  # Pouhon
                (600, 380, 'corner'),
                (550, 390, 'straight'),
                (500, 395, 'brake_zone'),  # Stavelot
                (450, 390, 'corner'),
                (400, 380, 'straight'),
                (350, 360, 'brake_zone'),  # Blanchimont
                (300, 330, 'corner'),
                (250, 300, 'straight'),
                (200, 280, 'brake_zone'),  # Bus Stop
                (150, 260, 'corner'),
                (100, 250, 'straight')     # Start/Finish
            ],
            'center': (400, 230),
            'scale': 1.0
        },
        'silverstone': {
            'name': 'Silverstone (British GP)',
            'path': [
                (100, 250, 'straight'),
                (200, 250, 'brake_zone'),  # Abbey
                (250, 220, 'corner'),
                (300, 180, 'straight'),
                (350, 150, 'brake_zone'),  # Village
                (400, 130, 'corner'),
                (450, 120, 'straight'),
                (550, 120, 'brake_zone'),  # Brooklands
                (600, 150, 'corner'),
                (650, 180, 'straight'),
                (700, 210, 'brake_zone'),  # Copse
                (700, 260, 'corner'),
                (680, 310, 'straight'),
                (650, 350, 'brake_zone'),  # Stowe
                (600, 380, 'corner'),
                (550, 390, 'straight'),
                (450, 390, 'straight'),
                (350, 380, 'brake_zone'),  # Club
                (300, 350, 'corner'),
                (250, 320, 'straight'),
                (200, 290, 'straight'),
                (150, 270, 'corner'),
                (100, 250, 'straight')     # Start/Finish
            ],
            'center': (400, 255),
            'scale': 1.0
        }
    }
    
    @staticmethod
    def get_track_layout(track_name: str) -> dict:
        """Get track visualization data"""
        track_name_lower = track_name.lower()
        if track_name_lower not in TrackVisualization.TRACK_LAYOUTS:
            track_name_lower = 'monaco'  # Default
        
        return TrackVisualization.TRACK_LAYOUTS[track_name_lower]
    
    @staticmethod
    def calculate_car_position(lap_progress: float, track_layout: dict) -> tuple:
        """
        Calculate car position on track based on lap progress
        
        Parameters:
        -----------
        lap_progress : float
            Progress through lap (0.0 to 1.0)
        track_layout : dict
            Track layout data
        
        Returns:
        --------
        position : tuple
            (x, y, is_braking)
        """
        path = track_layout['path']
        n_points = len(path)
        
        # Find position in path
        index = int(lap_progress * n_points) % n_points
        point = path[index]
        
        x, y, sector_type = point
        is_braking = (sector_type == 'brake_zone')
        
        return (x, y, is_braking)