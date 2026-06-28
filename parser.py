import re
import datetime
from config import CATEGORY_KEYWORDS, REWARD_PARTNERS

def parse_transaction_alert(raw_text: str) -> dict:
    """
    Parses an unstructured transaction alert string and returns a structured transaction dictionary.
    """
    text_lower = raw_text.lower()
    
    # 1. Extract Amount
    # First, try to match with an explicit currency prefix (highly reliable)
    amount_match = re.search(r'(?:rs\.?|inr|rupees)\s*([\d,]+(?:\.\d{2})?)', raw_text, re.IGNORECASE)
    
    if not amount_match:
        # Fallback: Match any number that is 1 to 6 digits long (ignoring long transaction/reference IDs)
        amount_match = re.search(r'\b\d{1,6}(?:\.\d{2})?\b', raw_text)
        
    amount = 0.0
    if amount_match:
        # Strip commas and convert to float
        amount_str = amount_match.group(1) if len(amount_match.groups()) > 0 and amount_match.group(1) else amount_match.group(0)
        amount_str = amount_str.replace(',', '')
        try:
            amount = float(amount_str)
        except ValueError:
            pass

    # 2. Extract Transaction Type (Credit vs Debit)
    # Default to debit unless credit keywords are found
    tx_type = "debit"
    credit_keywords = ["received", "credited", "added", "refunded", "deposit", "inward"]
    if any(keyword in text_lower for keyword in credit_keywords):
        tx_type = "credit"

    # 3. Identify Merchant & Auto-Assign Category
    merchant = "Unknown"
    category = "Miscellaneous"
    
    # First, check if any known merchant keyword is explicitly present in the text
    all_keywords = []
    for cat, keywords in CATEGORY_KEYWORDS.items():
        all_keywords.extend(keywords)
    
    found_merchant_keyword = None
    for keyword in all_keywords:
        if keyword in text_lower:
            found_merchant_keyword = keyword
            break
            
    # Heuristic to find merchant name in the string (e.g., after "to", "from", "at")
    # "Paid Rs. 250 to Zomato" -> Zomato
    # "Received Rs. 1,200 from Private Company" -> Private Company
    merchant_match = re.search(r'(?:to|from|at)\s+([A-Za-z0-9\s]+?)(?:\s+(?:for|via|on|ref|account|a/c|limit)|$)', raw_text, re.IGNORECASE)
    
    if merchant_match:
        merchant = merchant_match.group(1).strip()
        # Clean up double spaces or trailing punctuation
        merchant = re.sub(r'\s+', ' ', merchant).strip(',. ')
    elif found_merchant_keyword:
        # Fallback to the matched keyword (capitalized) if no preposition match
        merchant = found_merchant_keyword.capitalize()

    # If the extracted merchant matches a known keyword, clean its name up
    merchant_lower = merchant.lower()
    for keyword in all_keywords:
        if keyword in merchant_lower or merchant_lower in keyword:
            # Standardize merchant name (e.g., "zomato for lunch" -> "Zomato")
            merchant = keyword.capitalize()
            break

    # Categorize based on keywords
    for cat, keywords in CATEGORY_KEYWORDS.items():
        if any(keyword in merchant.lower() or keyword in text_lower for keyword in keywords):
            category = cat
            break

    # 4. Vibe Check (Expected Savings)
    # Triggers if outbound (debit) AND (contains "cashback" OR merchant is a reward partner)
    expected_savings = None
    if tx_type == "debit":
        has_cashback_keyword = "cashback" in text_lower
        is_reward_partner = merchant.lower() in REWARD_PARTNERS
        
        if has_cashback_keyword or is_reward_partner:
            # Simulate a 5% savings rate
            expected_savings = round(amount * 0.05, 2)

    # 5. Generate structured object
    tx_id = f"tx_{int(datetime.datetime.now().timestamp() * 1000)}"
    timestamp = datetime.datetime.now().isoformat().split('.')[0]

    return {
        "id": tx_id,
        "raw_text": raw_text,
        "amount": amount,
        "type": tx_type,
        "merchant": merchant,
        "timestamp": timestamp,
        "category": category,
        "expected_savings": expected_savings
    }
