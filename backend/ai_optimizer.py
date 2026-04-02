"""
AI-Powered Configuration Optimizer
===================================
Learn from simulation history to recommend optimal settings
"""

import numpy as np
from typing import Dict, List, Tuple
from dataclasses import dataclass
from datetime import datetime

@dataclass
class SimulationRecord:
    """Store simulation result for learning"""
    track: str
    material: str
    cooling: float
    channels: str
    weather: str
    pad_compound: str
    peak_temp: float
    material_limit: float
    pad_wear: float
    glazing_risk: float
    timestamp: datetime
    score: float  # Overall quality score

class AIOptimizer:
    """
    AI-powered optimizer that learns from simulation history
    
    Uses physics-based heuristics + historical data analysis
    """
    
    # In-memory storage (in production, use database)
    simulation_history: List[SimulationRecord] = []
    
    @classmethod
    def add_simulation(cls, track: str, material: str, cooling: float,
                      channels: str, weather: str, pad_compound: str,
                      peak_temp: float, material_limit: float,
                      pad_wear: float, glazing_risk: float):
        """Add simulation result to learning history"""
        
        # Calculate quality score (0-100)
        score = cls._calculate_score(
            peak_temp, material_limit, pad_wear, glazing_risk
        )
        
        record = SimulationRecord(
            track=track,
            material=material,
            cooling=cooling,
            channels=channels,
            weather=weather,
            pad_compound=pad_compound,
            peak_temp=peak_temp,
            material_limit=material_limit,
            pad_wear=pad_wear,
            glazing_risk=glazing_risk,
            timestamp=datetime.now(),
            score=score
        )
        
        cls.simulation_history.append(record)
        
        # Keep only last 100 simulations
        if len(cls.simulation_history) > 100:
            cls.simulation_history = cls.simulation_history[-100:]
    
    @classmethod
    def _calculate_score(cls, peak_temp: float, material_limit: float,
                        pad_wear: float, glazing_risk: float) -> float:
        """Calculate quality score for a configuration"""
        score = 100.0
        
        # Temperature penalty (most important)
        temp_margin = material_limit - peak_temp
        if temp_margin < 0:
            score -= abs(temp_margin) * 0.5  # Over limit is bad
        elif temp_margin > 200:
            score -= 10  # Too much margin = inefficient
        
        # Pad wear penalty
        if pad_wear > 1.0:  # > 1mm worn
            score -= (pad_wear - 1.0) * 20
        
        # Glazing penalty
        if glazing_risk > 50:
            score -= (glazing_risk - 50) * 0.3
        
        return max(0, min(100, score))
    
    @classmethod
    def find_similar_configs(cls, track: str, material: str, 
                            weather: str) -> List[SimulationRecord]:
        """Find historical configs with same track/material/weather"""
        similar = []
        
        for record in cls.simulation_history:
            if (record.track == track and 
                record.material == material and 
                record.weather == weather):
                similar.append(record)
        
        # Sort by score (best first)
        similar.sort(key=lambda x: x.score, reverse=True)
        
        return similar
    
    @classmethod
    def optimize_for_track(cls, track: str, material: str, 
                          weather: str, laps: int) -> dict:
        """
        Recommend optimal configuration based on learning
        
        Returns:
        --------
        recommendation : dict
            Optimal settings + confidence score
        """
        
        # Find similar past simulations
        similar = cls.find_similar_configs(track, material, weather)
        
        if len(similar) >= 3:
            # Learned recommendation (high confidence)
            best = similar[0]  # Highest scored config
            
            confidence = min(95, 60 + len(similar) * 5)  # More data = higher confidence
            
            recommendation = {
                'cooling': best.cooling,
                'channels': best.channels,
                'pad_compound': best.pad_compound,
                'confidence_percent': confidence,
                'reasoning': f"Based on {len(similar)} similar simulations. Best config scored {best.score:.1f}/100.",
                'source': 'LEARNED',
                'alternative_configs': []
            }
            
            # Add top 3 alternatives
            for i, alt in enumerate(similar[1:4], 1):
                recommendation['alternative_configs'].append({
                    'rank': i + 1,
                    'cooling': alt.cooling,
                    'channels': alt.channels,
                    'pad_compound': alt.pad_compound,
                    'score': alt.score
                })
            
        else:
            # Physics-based recommendation (lower confidence)
            recommendation = cls._physics_based_recommendation(
                track, material, weather, laps
            )
            recommendation['confidence_percent'] = 40 + len(similar) * 10
            recommendation['source'] = 'PHYSICS'
            recommendation['reasoning'] = f"Physics-based estimate (only {len(similar)} similar sims in history)."
        
        return recommendation
    
    @classmethod
    def _physics_based_recommendation(cls, track: str, material: str,
                                     weather: str, laps: int) -> dict:
        """Fallback: physics-based heuristics"""
        
        # Track difficulty (affects braking intensity)
        track_intensity = {
            'monaco': 0.9,      # High braking
            'monza': 0.6,       # Low braking
            'spa': 0.75,        # Medium
            'silverstone': 0.7  # Medium-low
        }.get(track.lower(), 0.75)
        
        # Material heat capacity
        material_factor = {
            'carbon_carbon': 1.0,
            'carbon_ceramic': 0.85,
            'steel': 0.7
        }.get(material.lower(), 1.0)
        
        # Weather adjustment
        if weather == 'wet':
            base_cooling = 15.0  # Less cooling needed (water helps)
        else:
            base_cooling = 25.0  # Standard dry
        
        # Adjust by track intensity
        recommended_cooling = base_cooling + (track_intensity * 10)
        
        # Adjust by laps (longer race = more cooling)
        if laps > 10:
            recommended_cooling += 5
        
        # Channel recommendation
        if track_intensity > 0.8:
            channels = 'advanced'
        elif track_intensity > 0.65:
            channels = 'basic'
        else:
            channels = 'none'
        
        # Pad compound (aggressive track = harder compound)
        if track_intensity > 0.8:
            pad_compound = 'hard'
        elif track_intensity > 0.65:
            pad_compound = 'medium'
        else:
            pad_compound = 'soft'
        
        return {
            'cooling': round(recommended_cooling, 1),
            'channels': channels,
            'pad_compound': pad_compound,
            'alternative_configs': []
        }
    
    @classmethod
    def get_learning_stats(cls) -> dict:
        """Get optimizer learning statistics"""
        if not cls.simulation_history:
            return {
                'total_simulations': 0,
                'average_score': 0,
                'best_score': 0,
                'learning_status': 'NO_DATA'
            }
        
        scores = [r.score for r in cls.simulation_history]
        
        return {
            'total_simulations': len(cls.simulation_history),
            'average_score': np.mean(scores),
            'best_score': max(scores),
            'learning_status': 'LEARNING' if len(cls.simulation_history) < 20 else 'TRAINED'
        }