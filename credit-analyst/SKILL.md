---
name: credit-analyst
description: Institutional-grade credit risk analysis (CRO Persona). Generates a "Credit Memo" assessing solvency, liquidity, and default probabilites (Merton Model, Altman Z-Score). incorporates 2026 Macro-Prudential trends (Affordability, ESG/Climate, Supply Chain).
version: 1.0.0
---

# Credit Analyst Skill

## Quick Reference
```
/credit-analyst TSLA
/credit-analyst AMC
```

## Workflow

### 1. [DISCOVER] Data Gathering
Fetch typical credit data. We need Balance Sheet (Leverage), Income Statement (Coverage), and Market Data (Merton Model).

```python
# 1. Financial Statements (5 Years for trend analysis)
income_stmt = get_income_statements(ticker="{TICKER}", period="annual", limit=5)
balance_sheet = get_balance_sheets(ticker="{TICKER}", period="annual", limit=5)
# Need TTM for latest ratios
income_stmt_ttm = get_income_statements(ticker="{TICKER}", period="ttm", limit=1)

# 2. Market Data (For Merton Model - Equity Volatility)
# Get 1 year of daily prices to calculate volatility
prices = get_prices(ticker="{TICKER}", start_date="{ONE_YEAR_AGO}", end_date="{TODAY}")

# 3. Company Facts (Market Cap, Sector)
facts = get_company_facts(ticker="{TICKER}")

# 4. News (For "Soft" Risks - ESG, Supply Chain)
news_risks = search_news(query="{TICKER} credit risk debt default lawsuit ESG supply chain", ticker="{TICKER}", max_results=5)
```

### 2. [PROCESS] Credit Metrics Calculation
Run the dedicated credit python module.

```python
from processing.ratios import calculate_credit_ratios
from processing.merton_model import calculate_merton_model
from processing.credit_rating import calculate_shadow_rating
import pandas as pd
import numpy as np

# --- 1. Prepare Data ---
# Extract latest values from API response objects (pseudo-code depending on actual API object structure)
# Assuming 'financials' dictionary is constructed from the API responses.

latest_bs = balance_sheet[0]
latest_is = income_stmt_ttm[0]
market_cap = facts.market_cap

# Calculate Volatility from prices
price_list = [p.close for p in prices]
returns = pd.Series(price_list).pct_change().dropna()
# Annualized volatility
volatility = returns.std() * np.sqrt(252)

# --- 2. Calculate Ratios ---
current_financials = {
    "current_assets": latest_bs.current_assets,
    "current_liabilities": latest_bs.current_liabilities,
    "inventory": latest_bs.inventory,
    "cash_and_equivalents": latest_bs.cash_and_cash_equivalents,
    "total_debt": latest_bs.total_debt,
    "total_equity": latest_bs.total_equity,
    "total_assets": latest_bs.total_assets,
    "ebitda": latest_is.ebitda,
    "interest_expense": latest_is.interest_expense,
    "revenue": latest_is.revenue,
    "operating_income": latest_is.operating_income
}

ratios = calculate_credit_ratios(current_financials)

# --- 3. Merton Model ---
# Risk free rate approx 4.5% (2026 assumption or fetch)
merton = calculate_merton_model(
    equity_value=market_cap,
    equity_volatility=volatility,
    total_debt=latest_bs.total_debt,
    risk_free_rate=0.045
)

# --- 4. Shadow Rating ---
# Need Altman Z (reuse from financial-researcher or simplified calc here)
# Simplified implementation for the script:
wc_to_assets = (latest_bs.current_assets - latest_bs.current_liabilities) / latest_bs.total_assets
re_to_assets = latest_bs.retained_earnings / latest_bs.total_assets # Approx
ebit_to_assets = latest_is.operating_income / latest_bs.total_assets
mcap_to_liab = market_cap / latest_bs.total_liabilities
sales_to_assets = latest_is.revenue / latest_bs.total_assets

z_score = 1.2*wc_to_assets + 1.4*re_to_assets + 3.3*ebit_to_assets + 0.6*mcap_to_liab + 0.999*sales_to_assets

ratings = calculate_shadow_rating(
    interest_coverage=ratios.interest_coverage if ratios.interest_coverage else 0,
    leverage_ratio=ratios.net_debt_to_ebitda if ratios.net_debt_to_ebitda else 0,
    merton_pd=merton.probability_of_default if merton else 1.0,
    altman_z=z_score
)
```

### 3. [ANALYZE] CRO Persona
Inject metrics into the CRO system prompt.

```python
# Load CRO prompt
cro_prompt = read_file("experts/cro.txt")
credit_memo_template = read_file("templates/credit_memo.md")

# Construct the User Message for the CRO
user_message = f"""
Analyze {facts.name} ({facts.ticker}).
Date: {TODAY}

QUANTITATIVE DATA:
- Market Cap: ${market_cap:,.0f}
- Enterprise Value: ${facts.enterprise_value:,.0f}
- Volatility (1Y): {volatility:.1%}

CREDIT RATIOS:
- Net Debt/EBITDA: {ratios.net_debt_to_ebitda:.2f}x
- Interest Coverage: {ratios.interest_coverage:.2f}x
- Quick Ratio: {ratios.quick_ratio:.2f}x
- Debt/Equity: {ratios.debt_to_equity:.2f}x

STRUCTURAL RISK (Merton):
- Distance to Default: {merton.distance_to_default:.2f}
- Implied Default Probability (1Y): {merton.probability_of_default:.2%}

BANKRUPTCY RISK (Altman Z):
- Z-Score: {z_score:.2f} ("{ratings['z_score_zone']}")

SYNTHETIC RATINGS:
- Based on Coverage: {ratings['implied_rating_coverage']}
- Based on PD: {ratings['implied_rating_pd']}
- Based on Leverage: {ratings['implied_rating_leverage']}

NEWS & CONTEXT:
{news_risks}

INSTRUCTIONS:
Fill out the Credit Memo template. Be harsh. Focus on the "2026 Trends" (Macro-Affordability, Climate/ESG, supply chain).
If the Z-score is low or leverage high, RECOMMEND DECLINE.
"""

# Call the LLM
Task(
    subagent_type="general-purpose",
    description="Generate Credit Memo",
    prompt=cro_prompt + "\n\n" + user_message
)
```

### 4. [REPORT] Output
Save the resulting Credit Memo to `reports/credit_memo_{TICKER}_{DATE}.md`.
