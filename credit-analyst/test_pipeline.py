"""
Test Credit Metrics
"""
import unittest
from processing.ratios import calculate_credit_ratios
from processing.merton_model import calculate_merton_model
from processing.credit_rating import calculate_shadow_rating

class TestCreditMetrics(unittest.TestCase):
    
    def test_ratios(self):
        financials = {
            "current_assets": 200,
            "current_liabilities": 100,
            "inventory": 50,
            "cash_and_equivalents": 20,
            "total_debt": 500,
            "total_equity": 500,
            "total_assets": 1000,
            "ebitda": 100,
            "interest_expense": 20,
            "revenue": 1000,
            "operating_income": 80
        }
        
        ratios = calculate_credit_ratios(financials)
        
        self.assertEqual(ratios.current_ratio, 2.0) # 200/100
        self.assertEqual(ratios.quick_ratio, 1.5) # (200-50)/100
        self.assertEqual(ratios.total_debt_to_ebitda, 5.0) # 500/100
        self.assertEqual(ratios.interest_coverage, 5.0) # 100/20
        
    def test_merton_model(self):
        # Case: Safe company
        # E = 100, Sigma_E = 0.2 (20%), Debt = 50, r = 0.05
        # V approx 150, Sigma_V approx 0.13
        # DD should be high
        result = calculate_merton_model(
            equity_value=10000,
            equity_volatility=0.20,
            total_debt=5000,
            risk_free_rate=0.05
        )
        
        print(f"\nSafe Company Merton: {result}")
        self.assertGreater(result.distance_to_default, 3.0) 
        self.assertLess(result.probability_of_default, 0.01)

        # Case: Distressed company
        # E = 100, Sigma_E = 0.8 (80%), Debt = 500
        result_bad = calculate_merton_model(
            equity_value=100,
            equity_volatility=0.80,
            total_debt=500,
            risk_free_rate=0.05
        )
        print(f"Distressed Company Merton: {result_bad}")
        self.assertGreater(result_bad.probability_of_default, 0.10) # > 10% PD

    def test_shadow_rating(self):
        # AAA Case
        rating = calculate_shadow_rating(
            interest_coverage=10.0, 
            leverage_ratio=0.5, 
            merton_pd=0.0001, 
            altman_z=4.0
        )
        self.assertEqual(rating['implied_rating_coverage'], 'AAA')
        self.assertEqual(rating['implied_rating_pd'], 'AAA')
        
        # Distressed Case
        rating_bad = calculate_shadow_rating(
            interest_coverage=0.5, 
            leverage_ratio=8.0, 
            merton_pd=0.20, 
            altman_z=0.5
        )
        self.assertEqual(rating_bad['implied_rating_coverage'], 'D')
        self.assertEqual(rating_bad['z_score_zone'], 'Distressed')

if __name__ == '__main__':
    unittest.main()
