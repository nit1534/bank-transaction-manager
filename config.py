# Configuration for the Bank Transaction UPI Summary & Categorization App

# Category keywords mapping (all lowercase for case-insensitive matching)
CATEGORY_KEYWORDS = {
    "Food & Dining": [
        "zomato", "swiggy", "starbucks", "dominos", "kfc", "mcdonalds", 
        "restaurant", "eats", "food", "pizza", "cafe", "blinkit", 
        "instamart", "zepto", "dhaba", "tea", "chai", "coffee", "bakery", "burger"
    ],
    "Travel": [
        "uber", "ola", "irctc", "rapido", "metro", "flight", "petrol", 
        "fuel", "makemytrip", "yatra", "cab", "train", "fastag", "toll", 
        "redbus", "bus", "parking", "auto"
    ],
    "Salary": [
        "salary", "stipend", "refund", "interest", "bonus", "dividend", 
        "payroll", "credited by"
    ]
}

# Reward partners for the "Vibe Check" feature
REWARD_PARTNERS = {"zomato", "swiggy", "uber", "ola", "starbucks", "makemytrip"}

# Initial mock transactions for the stream
MOCK_TRANSACTIONS = [
    {
        "id": "tx_1",
        "raw_text": "Paid Rs. 250 to Zomato for lunch",
        "amount": 250.0,
        "type": "debit",
        "merchant": "Zomato",
        "timestamp": "2026-06-28T12:00:00",
        "category": "Food & Dining",
        "expected_savings": 12.5  # 5% reward points
    },
    {
        "id": "tx_2",
        "raw_text": "Received Rs. 45,000 from Acme Corp - Salary",
        "amount": 45000.0,
        "type": "credit",
        "merchant": "Acme Corp",
        "timestamp": "2026-06-28T09:30:00",
        "category": "Salary",
        "expected_savings": None
    },
    {
        "id": "tx_3",
        "raw_text": "Paid Rs. 1,200 to MakeMyTrip for hotel booking",
        "amount": 1200.0,
        "type": "debit",
        "merchant": "MakeMyTrip",
        "timestamp": "2026-06-27T18:45:00",
        "category": "Travel",
        "expected_savings": 60.0  # 5% reward points
    },
    {
        "id": "tx_4",
        "raw_text": "Paid Rs. 180 to Uber - Cashback of Rs. 10 pending",
        "amount": 180.0,
        "type": "debit",
        "merchant": "Uber",
        "timestamp": "2026-06-27T14:20:00",
        "category": "Travel",
        "expected_savings": 9.0  # 5% reward points
    },
    {
        "id": "tx_5",
        "raw_text": "Paid Rs. 99 to Spotify India",
        "amount": 99.0,
        "type": "debit",
        "merchant": "Spotify",
        "timestamp": "2026-06-26T22:10:00",
        "category": "Miscellaneous",
        "expected_savings": None
    },
    {
        "id": "tx_6",
        "raw_text": "Received Rs. 1,500 from John Doe",
        "amount": 1500.0,
        "type": "credit",
        "merchant": "John Doe",
        "timestamp": "2026-06-26T11:05:00",
        "category": "Miscellaneous",
        "expected_savings": None
    }
]
