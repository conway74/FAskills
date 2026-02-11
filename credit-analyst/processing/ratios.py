"""
Credit Risk Ratios Calculator
Calculates key financial ratios used in credit analysis:
- Liquidity: Current Ratio, Quick Ratio, Cash Ratio
- Solvency: Debt/EBITDA, Net Debt/EBITDA, Interest Coverage, Debt/Equity
- Profitability: EBITDA Margin, Operating Margin
- Efficiency: Asset Turnover
"""

from dataclasses import dataclass
from typing import Dict, Optional

@dataclass
class CreditRatios:
    # Liquidity
    current_ratio: Optional[float]
    quick_ratio: Optional[float]
    cash_ratio: Optional[float]
    
    # Solvency
    total_debt_to_ebitda: Optional[float]
    net_debt_to_ebitda: Optional[float]
    interest_coverage: Optional[float] # EBITDA / Interest Expense
    debt_to_equity: Optional[float]
    debt_to_assets: Optional[float]
    
    # Profitability (Credit focus)
    ebitda_margin: Optional[float]
    operating_margin: Optional[float]

def calculate_credit_ratios(
    financials: Dict[str, float]
) -> CreditRatios:
    """
    Calculate credit ratios from standardized financial dictionary.
    Expected keys in financials:
    - current_assets
    - current_liabilities
    - inventory
    - cash_and_equivalents
    - total_debt
    - total_equity
    - total_assets
    - ebitda
    - interest_expense
    - revenue
    - operating_income
    """
    
    def safe_div(n, d):
        return n / d if d and d != 0 else None

    # Liquidity
    current_ratio = safe_div(financials.get('current_assets'), financials.get('current_liabilities'))
    
    quick_assets = (financials.get('current_assets', 0) - financials.get('inventory', 0))
    quick_ratio = safe_div(quick_assets, financials.get('current_liabilities'))
    
    cash_ratio = safe_div(financials.get('cash_and_equivalents'), financials.get('current_liabilities'))

    # Solvency
    total_debt = financials.get('total_debt', 0)
    cash = financials.get('cash_and_equivalents', 0)
    net_debt = total_debt - cash
    ebitda = financials.get('ebitda')
    
    total_debt_to_ebitda = safe_div(total_debt, ebitda)
    net_debt_to_ebitda = safe_div(net_debt, ebitda)
    
    # Interest Coverage (EBITDA / Interest) - Interest is usually positive in expense, but check sign
    interest_expense = abs(financials.get('interest_expense', 0))
    interest_coverage = safe_div(ebitda, interest_expense)
    
    debt_to_equity = safe_div(total_debt, financials.get('total_equity'))
    debt_to_assets = safe_div(total_debt, financials.get('total_assets'))

    # Profitability
    revenue = financials.get('revenue')
    ebitda_margin = safe_div(ebitda, revenue)
    operating_margin = safe_div(financials.get('operating_income'), revenue)

    return CreditRatios(
        current_ratio=current_ratio,
        quick_ratio=quick_ratio,
        cash_ratio=cash_ratio,
        total_debt_to_ebitda=total_debt_to_ebitda,
        net_debt_to_ebitda=net_debt_to_ebitda,
        interest_coverage=interest_coverage,
        debt_to_equity=debt_to_equity,
        debt_to_assets=debt_to_assets,
        ebitda_margin=ebitda_margin,
        operating_margin=operating_margin
    )
