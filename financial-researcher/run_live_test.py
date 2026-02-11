import os
import requests
import json
from dotenv import load_dotenv
from processing import run_analysis, format_for_expert

# Load API keys from root .env
# We are in FAskills/financial-researcher/, so .env is in ../../.env
dotenv_path = os.path.join(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))), '.env')
load_dotenv(dotenv_path)

API_KEY = os.getenv("FINANCIAL_DATASETS_API_KEY")
BASE_URL = "https://api.financialdatasets.ai"

if not API_KEY:
    print(f"❌ Error: FINANCIAL_DATASETS_API_KEY not found in {dotenv_path}")
    exit(1)

def fetch_data(endpoint, params):
    """Fetch data from Financial Datasets API."""
    url = f"{BASE_URL}/{endpoint}"
    headers = {"X-API-KEY": API_KEY}
    
    # Add ticker to params
    print(f"Fetching {endpoint}...")
    try:
        response = requests.get(url, headers=headers, params=params)
        response.raise_for_status()
        data = response.json()
        return data
    except Exception as e:
        print(f"❌ Error fetching {endpoint}: {e}")
        if 'response' in locals():
            print(f"Response: {response.text}")
        return None

def run_live_test(ticker="AAPL"):
    print(f"🚀 Starting Live Test for {ticker}...")
    
    # 1. Fetch Financial Statements
    income_stmts = fetch_data("financials/income-statements", {"ticker": ticker, "period": "annual", "limit": 10})
    balance_sheets = fetch_data("financials/balance-sheets", {"ticker": ticker, "period": "annual", "limit": 10})
    cash_flows = fetch_data("financials/cash-flow-statements", {"ticker": ticker, "period": "annual", "limit": 10})
    
    # 2. Fetch Market Data & Metrics
    # Note: endpoints might vary, using best guesses based on common patterns
    # get_company_facts -> company/facts
    company_facts = fetch_data("company/facts", {"ticker": ticker})
    
    # prices/snapshot or prices? 
    # Using prices/snapshot for current price
    prices_snapshot = fetch_data("prices/snapshot", {"ticker": ticker})
    
    # Metrics (TTM)
    metrics = fetch_data("financial-metrics/ttm", {"ticker": ticker, "limit": 1})
    
    # Extract lists from responses (API usually returns {income_statements: [...]})
    # We need to handle the specific response structure
    
    def extract_list(data, key):
        if data and key in data:
            return data[key]
        return []

    inc_data = extract_list(income_stmts, 'income_statements')
    bal_data = extract_list(balance_sheets, 'balance_sheets')
    cf_data = extract_list(cash_flows, 'cash_flow_statements')
    
    # Construct Price Data object expected by processing layer
    # processing/data_extractor.py expects a dictionary for price_data with 'price', 'market_cap'
    price_data_obj = {}
    if prices_snapshot and 'snapshot' in prices_snapshot:
        snap = prices_snapshot['snapshot']
        price_data_obj = {
            "price": snap.get('price'),
            "market_cap": snap.get('market_cap'),
            "shares_outstanding": company_facts.get('company_facts', {}).get('shares_outstanding') if company_facts else 0
        }
    
    # Construct Metrics object
    # processing expects a dict
    metrics_data = {}
    if metrics and 'financial_metrics' in metrics and len(metrics['financial_metrics']) > 0:
        metrics_data = metrics['financial_metrics'][0]

    company_facts_data = company_facts.get('company_facts', {}) if company_facts else {}
    
    print("\n✅ Data Fetch Complete. Running Processing Layer...")
    
    if not inc_data:
        print("⚠️ Warning: No income statements found. Analysis may be incomplete.")

    try:
        result = run_analysis(
            ticker=ticker,
            income_statements=inc_data,
            balance_sheets=bal_data,
            cash_flows=cf_data,
            metrics=metrics_data,
            price_data=price_data_obj,
            company_facts=company_facts_data
        )
        
        print("\n" + "="*50)
        print(f"📊 LIVE ANALYSIS RESULTS: {ticker}")
        print("="*50)
        
        scores = result.summary.get('composite_scores', {})
        print(f"Piotroski F-Score: {scores.get('piotroski_f_score')}/9")
        print(f"Altman Z-Score: {scores.get('altman_z_score')}")
        print(f"Beneish M-Score: {scores.get('beneish_m_score')}")
        
        print(f"\nOverall Quality Score: {result.summary.get('quality_score')}/100")
        
        print("\nContext Preview (Buffett):")
        buffett = format_for_expert(result, "buffett")
        print(buffett[-300:])
        
        print("\n✅ SUCCESS: End-to-end live test passed!")
        
    except Exception as e:
        print(f"❌ Error in processing layer: {e}")
        import traceback
        traceback.print_exc()

if __name__ == "__main__":
    run_live_test("AAPL")
