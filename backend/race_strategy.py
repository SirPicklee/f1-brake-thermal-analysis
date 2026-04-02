"""
Race Strategy Advisor
=====================
Optimize pit stop strategy for brake components
"""

import numpy as np

class RaceStrategyAdvisor:
    """
    Calculate optimal pit stop strategy for brake management
    
    Considerations:
    - Brake disc/pad wear rates
    - Temperature management
    - Compound degradation
    - Race distance
    """
    
    @staticmethod
    def calculate_pit_strategy(race_laps: int, 
                               wear_rate_mm_per_lap: float,
                               initial_pad_thickness: float = 12.0,
                               initial_disc_condition: float = 100.0,
                               critical_pad_thickness: float = 3.0,
                               critical_disc_condition: float = 60.0) -> dict:
        """
        Calculate optimal pit stop strategy
        
        Parameters:
        -----------
        race_laps : int
            Total race distance (laps)
        wear_rate_mm_per_lap : float
            Average pad wear per lap (mm)
        initial_pad_thickness : float
            Starting pad thickness (mm)
        initial_disc_condition : float
            Starting disc quality (%)
        critical_pad_thickness : float
            Minimum safe pad thickness (mm)
        critical_disc_condition : float
            Minimum safe disc condition (%)
        
        Returns:
        --------
        strategy : dict
            Pit stop recommendations
        """
        # Calculate how many laps each component can last
        pad_max_laps = int((initial_pad_thickness - critical_pad_thickness) / wear_rate_mm_per_lap)
        
        # Disc degradation (0.5% per lap from thermal cycling)
        disc_degradation_per_lap = 0.5
        disc_max_laps = int((initial_disc_condition - critical_disc_condition) / disc_degradation_per_lap)
        
        # Limiting factor
        max_stint_length = min(pad_max_laps, disc_max_laps)
        
        # Generate strategies
        strategies = []
        
        # No-stop strategy (if possible)
        if max_stint_length >= race_laps:
            strategies.append({
                'name': '0-Stop Strategy',
                'n_stops': 0,
                'stop_laps': [],
                'stint_lengths': [race_laps],
                'total_pit_time': 0,
                'risk_level': 'LOW',
                'recommendation': f"No pit stops needed - components last {max_stint_length} laps"
            })
        
        # 1-Stop strategy
        if race_laps > max_stint_length:
            stop_lap = int(race_laps / 2)
            stint1 = stop_lap
            stint2 = race_laps - stop_lap
            
            strategies.append({
                'name': '1-Stop Strategy',
                'n_stops': 1,
                'stop_laps': [stop_lap],
                'stint_lengths': [stint1, stint2],
                'total_pit_time': 25,  # 25 seconds for brake change
                'risk_level': 'MEDIUM' if max(stint1, stint2) > max_stint_length * 0.9 else 'LOW',
                'recommendation': f"Pit on lap {stop_lap} for brake component change"
            })
        
        # 2-Stop strategy
        if race_laps > max_stint_length * 1.5:
            stop1 = int(race_laps / 3)
            stop2 = int(2 * race_laps / 3)
            stint1 = stop1
            stint2 = stop2 - stop1
            stint3 = race_laps - stop2
            
            strategies.append({
                'name': '2-Stop Strategy',
                'n_stops': 2,
                'stop_laps': [stop1, stop2],
                'stint_lengths': [stint1, stint2, stint3],
                'total_pit_time': 50,  # 2 x 25 seconds
                'risk_level': 'LOW',
                'recommendation': f"Pit on laps {stop1} and {stop2}"
            })
        
        # 3-Stop strategy (for very long races)
        if race_laps > max_stint_length * 2.5:
            stop1 = int(race_laps / 4)
            stop2 = int(race_laps / 2)
            stop3 = int(3 * race_laps / 4)
            
            strategies.append({
                'name': '3-Stop Strategy',
                'n_stops': 3,
                'stop_laps': [stop1, stop2, stop3],
                'stint_lengths': [stop1, stop2-stop1, stop3-stop2, race_laps-stop3],
                'total_pit_time': 75,  # 3 x 25 seconds
                'risk_level': 'LOW',
                'recommendation': f"Pit on laps {stop1}, {stop2}, and {stop3}"
            })
        
        # Find optimal strategy (fewest stops while maintaining safety)
        if strategies:
            # Prefer fewest stops with LOW risk
            optimal = None
            for s in strategies:
                if s['risk_level'] == 'LOW':
                    if optimal is None or s['n_stops'] < optimal['n_stops']:
                        optimal = s
            
            if optimal is None:
                optimal = strategies[0]
        else:
            optimal = None
        
        return {
            'max_stint_length': max_stint_length,
            'pad_limited': pad_max_laps < disc_max_laps,
            'all_strategies': strategies,
            'optimal_strategy': optimal
        }
    
    @staticmethod
    def analyze_tire_brake_correlation(brake_compound: str, tire_compound: str) -> dict:
        """
        Analyze tire-brake compound compatibility
        
        Returns:
        --------
        analysis : dict
            Compatibility analysis
        """
        # Compound wear rates (relative)
        brake_wear = {'soft': 1.5, 'medium': 1.0, 'hard': 0.7}
        tire_wear = {'soft': 1.8, 'medium': 1.0, 'hard': 0.6}
        
        brake_rate = brake_wear.get(brake_compound, 1.0)
        tire_rate = tire_wear.get(tire_compound, 1.0)
        
        # Calculate mismatch
        mismatch = abs(brake_rate - tire_rate)
        
        if mismatch < 0.3:
            compatibility = 'EXCELLENT'
            recommendation = f"{brake_compound.capitalize()} brake + {tire_compound.capitalize()} tire: Perfect match"
        elif mismatch < 0.6:
            compatibility = 'GOOD'
            recommendation = f"{brake_compound.capitalize()} brake + {tire_compound.capitalize()} tire: Compatible"
        else:
            compatibility = 'POOR'
            if brake_rate > tire_rate:
                recommendation = f"⚠️ Brake pads wear faster than tires - consider harder brake compound"
            else:
                recommendation = f"⚠️ Tires wear faster than brakes - consider softer brake compound"
        
        return {
            'compatibility': compatibility,
            'recommendation': recommendation,
            'brake_wear_factor': brake_rate,
            'tire_wear_factor': tire_rate
        }