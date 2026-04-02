"""
Side-by-Side Comparison Analyzer
=================================
Compare two different brake configurations
"""

import numpy as np

class ComparisonAnalyzer:
    """
    Analyze and compare two simulation results
    """
    
    @staticmethod
    def compare_configurations(config_a: dict, config_b: dict) -> dict:
        """
        Compare two simulation configurations
        
        Parameters:
        -----------
        config_a : dict
            First simulation result
        config_b : dict
            Second simulation result
        
        Returns:
        --------
        comparison : dict
            Detailed comparison metrics
        """
        comparison = {
            'temperature': {},
            'performance': {},
            'durability': {},
            'overall': {}
        }
        
        # Temperature comparison
        temp_a = config_a.get('peak_temp', 0)
        temp_b = config_b.get('peak_temp', 0)
        
        comparison['temperature'] = {
            'config_a': temp_a,
            'config_b': temp_b,
            'difference': temp_b - temp_a,
            'percent_change': ((temp_b - temp_a) / temp_a * 100) if temp_a > 0 else 0,
            'winner': 'A' if temp_a < temp_b else 'B'
        }
        
        # Brake efficiency comparison
        fade_a = config_a.get('data', {}).get('fade', [100])
        fade_b = config_b.get('data', {}).get('fade', [100])
        
        min_fade_a = min(fade_a) if fade_a else 100
        min_fade_b = min(fade_b) if fade_b else 100
        
        comparison['performance'] = {
            'config_a_efficiency': min_fade_a,
            'config_b_efficiency': min_fade_b,
            'difference': min_fade_b - min_fade_a,
            'winner': 'A' if min_fade_a > min_fade_b else 'B'
        }
        
        # Pad wear comparison
        pad_a = config_a.get('pad_wear', {})
        pad_b = config_b.get('pad_wear', {})
        
        wear_a = 12.0 - pad_a.get('current_thickness_mm', 12.0)
        wear_b = 12.0 - pad_b.get('current_thickness_mm', 12.0)
        
        comparison['durability'] = {
            'config_a_wear_mm': wear_a,
            'config_b_wear_mm': wear_b,
            'difference': wear_b - wear_a,
            'winner': 'A' if wear_a < wear_b else 'B'
        }
        
        # Overall score
        # Lower temp = +1, Better efficiency = +1, Less wear = +1
        score_a = 0
        score_b = 0
        
        if comparison['temperature']['winner'] == 'A':
            score_a += 1
        else:
            score_b += 1
            
        if comparison['performance']['winner'] == 'A':
            score_a += 1
        else:
            score_b += 1
            
        if comparison['durability']['winner'] == 'A':
            score_a += 1
        else:
            score_b += 1
        
        # Calculate winner first
        winner = 'A' if score_a > score_b else 'B' if score_b > score_a else 'TIE'
        
        comparison['overall'] = {
            'score_a': score_a,
            'score_b': score_b,
            'winner': winner
        }
        
        # Generate recommendation after winner is set
        comparison['overall']['recommendation'] = ComparisonAnalyzer._generate_recommendation(comparison)
        
        return comparison
    
    @staticmethod
    def _generate_recommendation(comparison: dict) -> str:
        """Generate recommendation based on comparison"""
        winner = comparison['overall']['winner']
        
        if winner == 'TIE':
            return "Both configurations perform similarly. Choose based on specific priorities."
        
        config_name = f"Configuration {winner}"
        
        strengths = []
        if comparison['temperature']['winner'] == winner:
            temp_diff = abs(comparison['temperature']['difference'])
            strengths.append(f"{temp_diff:.1f}°C cooler")
        
        if comparison['performance']['winner'] == winner:
            eff_diff = abs(comparison['performance']['difference'])
            strengths.append(f"{eff_diff:.1f}% better braking")
        
        if comparison['durability']['winner'] == winner:
            wear_diff = abs(comparison['durability']['difference'])
            strengths.append(f"{wear_diff:.2f}mm less wear")
        
        strengths_text = ", ".join(strengths)
        
        return f"{config_name} is recommended: {strengths_text}."