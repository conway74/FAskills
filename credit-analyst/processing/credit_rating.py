"""
Credit Rating Logic
Maps quantitative metrics (Interest Coverage, Leverage, Z-Score, Merton PD) 
to a synthetic "Shadow Rating" scale (AAA to D).
"""

from typing import Dict, Tuple

def get_rating_from_pd(pd: float) -> str:
    """Map 1-year Probability of Default to Rating."""
    if pd <= 0.0005: return "AAA"
    if pd <= 0.0010: return "AA+"
    if pd <= 0.0020: return "AA"
    if pd <= 0.0030: return "AA-"
    if pd <= 0.0050: return "A+"
    if pd <= 0.0080: return "A"
    if pd <= 0.0120: return "A-"
    if pd <= 0.0200: return "BBB+"
    if pd <= 0.0350: return "BBB"
    if pd <= 0.0500: return "BBB-" # Investment Grade cutoff
    if pd <= 0.0800: return "BB+"
    if pd <= 0.1200: return "BB"
    if pd <= 0.1800: return "BB-"
    if pd <= 0.2500: return "B+"
    if pd <= 0.3500: return "B"
    if pd <= 0.5000: return "B-"
    return "CCC/D"

def get_rating_from_coverage(coverage: float) -> str:
    """Map Interest Coverage Ratio to Rating (Damodaran tables approx)."""
    if coverage > 8.5: return "AAA"
    if coverage > 6.5: return "AA"
    if coverage > 5.5: return "A+"
    if coverage > 4.25: return "A"
    if coverage > 3.0: return "A-"
    if coverage > 2.5: return "BBB"
    if coverage > 2.0: return "BB+" # Investment Grade cutoff often ~2.5-3
    if coverage > 1.75: return "BB"
    if coverage > 1.5: return "B+"
    if coverage > 1.25: return "B"
    if coverage > 0.8: return "B-"
    if coverage > 0.5: return "CCC"
    return "D"

def calculate_shadow_rating(
    interest_coverage: float,
    leverage_ratio: float, # Debt/EBITDA
    merton_pd: float,
    altman_z: float
) -> Dict[str, str]:
    """
    Synthesize a shadow rating from multiple inputs.
    """
    
    # 1. Coverage Rating
    rating_coverage = get_rating_from_coverage(interest_coverage)
    
    # 2. PD Rating
    rating_pd = get_rating_from_pd(merton_pd)
    
    # 3. Z-Score implies
    # > 3.0 Safe (~BBB or better)
    # 1.8 - 3.0 Grey (~BB range)
    # < 1.8 Distress (~B/CCC)
    if altman_z > 3.0: rating_z = "Investment Grade"
    elif altman_z > 1.8: rating_z = "Speculative"
    else: rating_z = "Distressed"
    
    # 4. Leverage Rating (Approximate)
    # < 1.5x ~ AA
    # < 2.5x ~ A
    # < 3.5x ~ BBB
    # < 4.5x ~ BB
    # < 5.5x ~ B
    if leverage_ratio < 1.0: rating_lev = "AAA"
    elif leverage_ratio < 2.0: rating_lev = "AA"
    elif leverage_ratio < 3.0: rating_lev = "A"
    elif leverage_ratio < 4.0: rating_lev = "BBB"
    elif leverage_ratio < 5.0: rating_lev = "BB"
    elif leverage_ratio < 6.0: rating_lev = "B"
    else: rating_lev = "CCC"
    
    return {
        "implied_rating_coverage": rating_coverage,
        "implied_rating_pd": rating_pd,
        "implied_rating_leverage": rating_lev,
        "z_score_zone": rating_z
    }
