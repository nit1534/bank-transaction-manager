import pandas as pd
from typing import List, Dict, Any

def calculate_financial_metrics(transactions: List[Dict[str, Any]]) -> Dict[str, Any]:
    """
    Uses Pandas to process the transaction list, isolate credits from debits,
    and calculate category-wise sums for the progress bars.
    """
    # Default values if no transactions exist
    default_metrics = {
        "total_income": 0.0,
        "total_expense": 0.0,
        "net_balance": 0.0,
        "category_sums": {
            "Food & Dining": 0.0,
            "Travel": 0.0,
            "Salary": 0.0,
            "Miscellaneous": 0.0
        },
        "category_percentages": {
            "Food & Dining": 0.0,
            "Travel": 0.0,
            "Salary": 0.0,
            "Miscellaneous": 0.0
        }
    }

    if not transactions:
        return default_metrics

    # Load into Pandas DataFrame
    df = pd.DataFrame(transactions)

    # 1. Isolate positive incoming (credit) from negative outbound (debit) values
    credit_mask = df['type'] == 'credit'
    debit_mask = df['type'] == 'debit'

    total_income = float(df.loc[credit_mask, 'amount'].sum())
    total_expense = float(df.loc[debit_mask, 'amount'].sum())
    net_balance = total_income - total_expense

    # 2. Update individual category sum values
    # Initialize all categories to 0.0
    categories = ["Food & Dining", "Travel", "Salary", "Miscellaneous"]
    category_sums = {cat: 0.0 for cat in categories}

    # For spending categories (Food, Travel, Misc), we subtract inbound (credits/refunds) from outbound (debits).
    # For income categories (Salary), we subtract outbound (debits/reversals) from inbound (credits).
    for cat in categories:
        cat_credits = df.loc[(df['category'] == cat) & credit_mask, 'amount'].sum()
        cat_debits = df.loc[(df['category'] == cat) & debit_mask, 'amount'].sum()
        
        if cat == "Salary":
            cat_sum = cat_credits - cat_debits
        else:
            cat_sum = cat_debits - cat_credits
            
        # Keep category sum non-negative for clean UI progress tracking
        category_sums[cat] = max(float(cat_sum), 0.0)

    # 3. Calculate progress percentages
    # We will define a target/budget limit for each category to show progress filling up.
    # Budgets:
    # Food & Dining: Rs. 5,000
    # Travel: Rs. 10,000
    # Salary (Target Income): Rs. 50,000
    # Miscellaneous: Rs. 5,000
    budgets = {
        "Food & Dining": 5000.0,
        "Travel": 10000.0,
        "Salary": 50000.0,
        "Miscellaneous": 5000.0
    }

    category_percentages = {}
    for cat in categories:
        limit = budgets[cat]
        current_sum = category_sums[cat]
        # Cap at 100% for progress bar display, but keep track of actual percentage
        pct = (current_sum / limit) if limit > 0 else 0.0
        category_percentages[cat] = min(pct, 1.0)

    return {
        "total_income": total_income,
        "total_expense": total_expense,
        "net_balance": net_balance,
        "category_sums": category_sums,
        "category_percentages": category_percentages,
        "budgets": budgets
    }
