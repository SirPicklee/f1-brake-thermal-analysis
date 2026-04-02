"""
Brake Pad Compound Selection Advisor
=====================================
Compare and recommend optimal pad compounds for track conditions
"""

import numpy as np
from pad_wear import PadWearAnalyzer
from glazing_risk import GlazingRiskAnalyzer

class CompoundSelectionAdvisor:
    """
    Analyze and recommend optimal brake pad compound
    """
    
    COMPOUND_CHARACTERISTICS = {
        'soft': {
            'name': 'Soft Compound',
            'grip_level': 10,        # Max friction (1-10)
            'durability': 3,         # Wear resistance (1-10)
            'temp_tolerance': 5,     # High temp resistance (1-10)
            'best_for': ['Monaco', 'Singapore', 'Hungary'],
            'conditions': 'Low-speed, technical tracks with heavy braking'
        },
        'medium': {
            'name': 'Medium Compound',
            'grip_level': 7,
            'durability': 7,
            'temp_tolerance': 7,
            'best_for': ['Silverstone', 'Barcelona', 'Austin'],
            'conditions': 'Balanced tracks with mixed corners'
        },
        'hard': {
            'name': 'Hard Compound',
            'grip_level': 5,
            'durability': 10,
            'temp_tolerance': 9,
            'best_for': ['Monza', 'Spa', 'Bahrain'],
            'conditions': 'High-speed tracks with sustained high temperatures'
        }
    }
    
    @staticmethod
    def get_compound_info(compound: str) -> dict:
        """Get detailed compound information"""
        return CompoundSelectionAdvisor.COMPOUND_CHARACTERISTICS.get(
            compound, 
            CompoundSelectionAdvisor.COMPOUND_CHARACTERISTICS['medium']
        )
    
    @staticmethod
    def compare_compounds(track_name: str, peak_temp: float) -> dict:
        """
        Compare all compounds for given conditions
        
        Returns recommendations based on:
        - Track type
        - Expected peak temperature
        - Trade-offs
        """
        results = {}
        
        for compound in ['soft', 'medium', 'hard']:
            info = CompoundSelectionAdvisor.COMPOUND_CHARACTERISTICS[compound]
            
            # Calculate suitability score (0-100)
            score = 0
            
            # Temperature match
            if peak_temp < 600:
                # Low temp - soft is best
                temp_score = {'soft': 100, 'medium': 70, 'hard': 40}[compound]
            elif peak_temp < 800:
                # Medium temp - medium is best
                temp_score = {'soft': 50, 'medium': 100, 'hard': 80}[compound]
            else:
                # High temp - hard is best
                temp_score = {'soft': 20, 'medium': 60, 'hard': 100}[compound]
            
            score += temp_score * 0.6  # 60% weight on temp match
            
            # Track match
            track_match = track_name.lower() in [t.lower() for t in info['best_for']]
            track_score = 100 if track_match else 50
            score += track_score * 0.4  # 40% weight on track type
            
            results[compound] = {
                'name': info['name'],
                'score': score,
                'grip': info['grip_level'],
                'durability': info['durability'],
                'temp_tolerance': info['temp_tolerance'],
                'conditions': info['conditions']
            }
        
        # Find best compound
        best = max(results.items(), key=lambda x: x[1]['score'])
        
        return {
            'compounds': results,
            'recommended': best[0],
            'recommendation_reason': f"Best suited for {peak_temp:.0f}°C peak temperature on {track_name}"
        }
    
    @staticmethod
    def get_trade_off_analysis(current_compound: str) -> dict:
        """
        Analyze trade-offs of current compound choice
        """
        info = CompoundSelectionAdvisor.COMPOUND_CHARACTERISTICS[current_compound]
        
        pros = []
        cons = []
        
        if current_compound == 'soft':
            pros.append("✅ Maximum grip and braking performance")
            pros.append("✅ Excellent initial bite")
            cons.append("⚠️ Rapid wear - frequent replacement needed")
            cons.append("⚠️ Low temperature tolerance - glazing risk")
            cons.append("⚠️ Not suitable for long stints")
            
        elif current_compound == 'medium':
            pros.append("✅ Balanced grip and durability")
            pros.append("✅ Good temperature range")
            pros.append("✅ Versatile for most conditions")
            cons.append("⚠️ Not optimal for extreme conditions")
            cons.append("⚠️ Compromises on both grip and durability")
            
        else:  # hard
            pros.append("✅ Excellent durability - minimal wear")
            pros.append("✅ High temperature tolerance")
            pros.append("✅ Consistent performance over long stints")
            cons.append("⚠️ Reduced initial grip")
            cons.append("⚠️ Requires warm-up for optimal performance")
            cons.append("⚠️ Less braking feel for driver")
        
        return {
            'compound': info['name'],
            'pros': pros,
            'cons': cons,
            'grip_level': info['grip_level'],
            'durability': info['durability'],
            'temp_tolerance': info['temp_tolerance']
        }