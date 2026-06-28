import streamlit as st
import datetime
import importlib

import config
import parser
import metrics

# Force reload helper modules so changes are picked up instantly by Streamlit
importlib.reload(config)
importlib.reload(parser)
importlib.reload(metrics)

from config import MOCK_TRANSACTIONS
from parser import parse_transaction_alert
from metrics import calculate_financial_metrics

# Set page configuration
st.set_page_config(
    page_title="UPI Transaction Manager",
    page_icon="💸",
    layout="wide",
    initial_sidebar_state="collapsed"
)

# Initialize Session State for transactions
if "transactions" not in st.session_state:
    st.session_state.transactions = list(MOCK_TRANSACTIONS)

# Callback to update transaction category
def update_tx_category(tx_id):
    new_category = st.session_state[f"select_{tx_id}"]
    for tx in st.session_state.transactions:
        if tx["id"] == tx_id:
            tx["category"] = new_category
            break

# Inject Paytm-inspired Custom CSS (White and Blue Theme)
st.markdown("""
<style>
    /* Main Background and Font */
    .stApp {
        background-color: #F4F6F9;
        font-family: 'Inter', -apple-system, BlinkMacSystemFont, sans-serif;
    }
    
    /* Header Customization */
    .header-container {
        background-color: #002970; /* Paytm Deep Navy */
        background-image: linear-gradient(135deg, #002970 0%, #00baf2 100%); /* Navy to Paytm Blue */
        padding: 24px;
        border-radius: 16px;
        margin-bottom: 24px;
        color: white;
        text-align: center;
        box-shadow: 0 4px 20px rgba(0, 186, 242, 0.15);
    }
    .header-title {
        margin: 0;
        font-size: 2.2rem;
        font-weight: 800;
        letter-spacing: -0.5px;
    }
    .header-subtitle {
        margin: 5px 0 0 0;
        font-size: 1rem;
        opacity: 0.9;
    }

    /* Metric Cards */
    .metric-card {
        background-color: white;
        padding: 20px;
        border-radius: 16px;
        border: 1px solid #E2E8F0;
        box-shadow: 0 4px 6px -1px rgba(0, 41, 112, 0.03), 0 2px 4px -1px rgba(0, 41, 112, 0.02);
        text-align: center;
        transition: transform 0.2s ease, box-shadow 0.2s ease;
    }
    .metric-card:hover {
        transform: translateY(-2px);
        box-shadow: 0 6px 12px -1px rgba(0, 41, 112, 0.06);
    }
    .metric-title {
        font-size: 0.85rem;
        color: #64748B;
        font-weight: 700;
        text-transform: uppercase;
        margin-bottom: 6px;
        letter-spacing: 0.5px;
    }
    .metric-value {
        font-size: 1.8rem;
        font-weight: 800;
        margin-bottom: 2px;
    }
    .val-income { color: #2E7D32; } /* Green */
    .val-expense { color: #D32F2F; } /* Red */
    .val-balance { color: #002970; } /* Paytm Navy */

    /* Progress Bars (Visual Analytics) */
    .progress-container {
        background-color: white;
        padding: 16px 20px;
        border-radius: 16px;
        border: 1px solid #E2E8F0;
        margin-bottom: 16px;
        box-shadow: 0 2px 4px rgba(0, 0, 0, 0.01);
    }
    .progress-header {
        display: flex;
        justify-content: space-between;
        align-items: center;
        margin-bottom: 8px;
        font-size: 0.95rem;
        font-weight: 700;
        color: #1E293B;
    }
    .progress-bar-bg {
        background-color: #E2E8F0;
        border-radius: 8px;
        height: 12px;
        width: 100%;
        overflow: hidden;
    }
    .progress-bar-fill {
        height: 100%;
        border-radius: 8px;
        background: linear-gradient(90deg, #00baf2 0%, #002970 100%);
        transition: width 0.6s cubic-bezier(0.4, 0, 0.2, 1);
    }
    
    /* Input Section */
    .input-container {
        background-color: white;
        padding: 20px;
        border-radius: 16px;
        border: 1px solid #E2E8F0;
        margin-bottom: 24px;
        box-shadow: 0 2px 4px rgba(0, 0, 0, 0.01);
    }

    /* Transaction Stream Card */
    .tx-card {
        background-color: white;
        border-radius: 16px;
        border: 1px solid #E2E8F0;
        padding: 18px;
        margin-bottom: 14px;
        box-shadow: 0 2px 4px rgba(0, 0, 0, 0.01);
        transition: border-color 0.2s ease, transform 0.2s ease, box-shadow 0.2s ease;
    }
    .tx-card:hover {
        border-color: #00baf2;
        transform: translateY(-1px);
        box-shadow: 0 4px 12px rgba(0, 186, 242, 0.05);
    }
    
    .tx-header {
        display: flex;
        justify-content: space-between;
        align-items: flex-start;
        margin-bottom: 8px;
    }
    
    .tx-merchant-block {
        display: flex;
        align-items: center;
        gap: 12px;
    }
    
    .tx-avatar {
        width: 40px;
        height: 40px;
        border-radius: 50%;
        background-color: #E8F5FE;
        color: #00baf2;
        display: flex;
        align-items: center;
        justify-content: center;
        font-weight: 700;
        font-size: 1.1rem;
    }
    
    .tx-merchant {
        font-weight: 700;
        font-size: 1.1rem;
        color: #002970;
    }
    
    .tx-time {
        font-size: 0.78rem;
        color: #64748B;
        margin-top: 2px;
    }
    
    .tx-amount-block {
        text-align: right;
    }
    
    .tx-amount {
        font-size: 1.2rem;
        font-weight: 800;
    }
    .tx-amount.debit {
        color: #D32F2F;
    }
    .tx-amount.credit {
        color: #2E7D32;
    }
    
    .tx-body {
        font-size: 0.95rem;
        color: #334155;
        background-color: #F8FAFC;
        padding: 10px 14px;
        border-radius: 8px;
        border-left: 3px solid #CBD5E1;
        margin-top: 8px;
        margin-bottom: 10px;
    }
    
    /* Vibe Check expected savings row */
    .savings-row {
        background-color: #E8F5E9;
        color: #2E7D32;
        padding: 8px 14px;
        border-radius: 8px;
        font-size: 0.85rem;
        font-weight: 700;
        margin-top: 10px;
        display: inline-flex;
        align-items: center;
        gap: 8px;
        border: 1px solid #C8E6C9;
        box-shadow: 0 1px 2px rgba(46, 125, 50, 0.05);
    }
    
    /* Selectbox Styling Override */
    div[data-baseweb="select"] {
        border-radius: 8px !important;
    }
</style>
""", unsafe_allow_html=True)

# 1. Title/Header (Paytm Style)
st.markdown("""
<div class="header-container">
    <h1 class="header-title">💸 Paytm Money Manager</h1>
    <p class="header-subtitle">Automated UPI Transaction Summary & Categorization</p>
</div>
""", unsafe_allow_html=True)

# Calculate metrics using Pandas
metrics = calculate_financial_metrics(st.session_state.transactions)

# 2. Visual Analytics Block (Top Panel)
# Row 1: Total Sum Cards
col1, col2, col3 = st.columns(3)
with col1:
    st.markdown(f"""
    <div class="metric-card">
        <div class="metric-title">Total Income</div>
        <div class="metric-value val-income">₹{metrics['total_income']:,.2f}</div>
    </div>
    """, unsafe_allow_html=True)
with col2:
    st.markdown(f"""
    <div class="metric-card">
        <div class="metric-title">Total Expenses</div>
        <div class="metric-value val-expense">₹{metrics['total_expense']:,.2f}</div>
    </div>
    """, unsafe_allow_html=True)
with col3:
    st.markdown(f"""
    <div class="metric-card">
        <div class="metric-title">Net Balance</div>
        <div class="metric-value val-balance">₹{metrics['net_balance']:,.2f}</div>
    </div>
    """, unsafe_allow_html=True)

st.markdown("<div style='margin-bottom: 20px;'></div>", unsafe_allow_html=True)

# Row 2: Category Progress Bars
st.markdown("<h3 style='color: #002970; font-weight: 700; margin-bottom: 15px;'>Spending & Income Tracks</h3>", unsafe_allow_html=True)
prog_cols = st.columns(4)
categories = ["Food & Dining", "Travel", "Salary", "Miscellaneous"]

for i, cat in enumerate(categories):
    with prog_cols[i]:
        current_sum = metrics['category_sums'][cat]
        budget = metrics['budgets'][cat]
        pct = metrics['category_percentages'][cat]
        pct_display = int(pct * 100)
        
        # Display different labels for Salary (Income) vs others (Expenses)
        track_label = "Received" if cat == "Salary" else "Spent"
        target_label = "Target" if cat == "Salary" else "Budget"
        
        st.markdown(f"""
        <div class="progress-container">
            <div class="progress-header">
                <span>{cat}</span>
                <span style="color: #00baf2;">{pct_display}%</span>
            </div>
            <div class="progress-bar-bg">
                <div class="progress-bar-fill" style="width: {pct_display}%;"></div>
            </div>
            <div style="display: flex; justify-content: space-between; font-size: 0.8rem; color: #64748B; margin-top: 8px;">
                <span>{track_label}: ₹{current_sum:,.0f}</span>
                <span>{target_label}: ₹{budget:,.0f}</span>
            </div>
        </div>
        """, unsafe_allow_html=True)

st.markdown("<hr style='border-top: 1px solid #E2E8F0; margin: 30px 0;'>", unsafe_allow_html=True)

# 3. Interactive Simulation / Input Section
st.markdown("<div class='input-container'>", unsafe_allow_html=True)
st.markdown("<h4 style='color: #002970; font-weight: 700; margin-top: 0; margin-bottom: 10px;'>Simulate Transaction Alert Event</h4>", unsafe_allow_html=True)

# Form to input transaction alert
with st.form("alert_simulation_form", clear_on_submit=True):
    alert_text = st.text_input(
        "Enter Raw Transaction SMS / Notification Text", 
        placeholder="e.g., Paid Rs. 350 to Swiggy for pizza",
        help="Type a transaction alert. The parser will extract the details and auto-categorize it."
    )
    submit_button = st.form_submit_button("Process Transaction Alert")

if submit_button and alert_text.strip():
    # Parse the alert text
    new_tx = parse_transaction_alert(alert_text)
    
    if new_tx["amount"] > 0:
        # Insert at the beginning of the list
        st.session_state.transactions.insert(0, new_tx)
        st.success(f"Successfully parsed! Added ₹{new_tx['amount']} to {new_tx['category']}.")
        st.rerun()
    else:
        st.error("Could not parse a valid transaction amount. Please try again (e.g., include 'Rs. 500').")

st.markdown("</div>", unsafe_allow_html=True)

# 4. The Transaction Stream (Chronological Feed)
st.markdown("<h3 style='color: #002970; font-weight: 700; margin-bottom: 15px;'>Transaction Timeline Feed</h3>", unsafe_allow_html=True)

if not st.session_state.transactions:
    st.info("No transactions to display. Paste a transaction alert above to get started!")
else:
    # Loop through transactions in reverse chronological order
    for tx in st.session_state.transactions:
        # Create unique layout for each card
        with st.container():
            # Card Wrapper
            # To embed Streamlit interactive elements next to HTML, we use st.columns
            card_col, dropdown_col = st.columns([4, 1])
            
            with card_col:
                # Format timestamp
                dt = datetime.datetime.fromisoformat(tx["timestamp"])
                formatted_time = dt.strftime("%d %b %Y, %I:%M %p")
                
                # Determine sign and class based on credit/debit
                sign = "+" if tx["type"] == "credit" else "-"
                amt_class = "credit" if tx["type"] == "credit" else "debit"
                
                # Assign Avatar Initial
                avatar_char = tx["merchant"][0].upper() if tx["merchant"] else "?"
                
                # Render HTML part of the card
                st.markdown(f"""
                <div class="tx-card">
                    <div class="tx-header">
                        <div class="tx-merchant-block">
                            <div class="tx-avatar">{avatar_char}</div>
                            <div>
                                <div class="tx-merchant">{tx['merchant']}</div>
                                <div class="tx-time">{formatted_time}</div>
                            </div>
                        </div>
                        <div class="tx-amount-block">
                            <div class="tx-amount {amt_class}">{sign} ₹{tx['amount']:,.2f}</div>
                        </div>
                    </div>
                    <div class="tx-body">
                        "{tx['raw_text']}"
                    </div>
                    {f'<div class="savings-row">💰 Expected Savings: +₹{tx["expected_savings"]:.2f} (5% Reward Partner Promo)</div>' if tx['expected_savings'] else ''}
                </div>
                """, unsafe_allow_html=True)
            
            with dropdown_col:
                st.markdown("<div style='margin-top: 15px;'></div>", unsafe_allow_html=True)
                # Categories list
                cat_options = ["Food & Dining", "Travel", "Salary", "Miscellaneous"]
                try:
                    default_idx = cat_options.index(tx["category"])
                except ValueError:
                    default_idx = 3 # Miscellaneous
                
                # Streamlit Selectbox to change category
                st.selectbox(
                    "Category Selector",
                    options=cat_options,
                    index=default_idx,
                    key=f"select_{tx['id']}",
                    on_change=update_tx_category,
                    args=(tx["id"],),
                    label_visibility="visible" # Visually labeled for clarity
                )
            
            # Spacing between cards
            st.markdown("<div style='margin-bottom: 8px;'></div>", unsafe_allow_html=True)
