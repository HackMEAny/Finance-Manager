from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from app.models import Category


DEFAULT_CATEGORIES = [
    {"name": "Food & Dining", "icon": "🍕", "color": "#ef4444",
     "keywords": ["swiggy", "zomato", "restaurant", "cafe", "pizza", "burger", "food", "dining", "eat", "dominos", "mcdonalds", "kfc", "starbucks", "subway", "uber eats", "doordash"]},
    {"name": "Shopping", "icon": "🛍️", "color": "#f59e0b",
     "keywords": ["amazon", "flipkart", "myntra", "ajio", "shopping", "mall", "store", "retail", "walmart", "target", "ebay"]},
    {"name": "Transport", "icon": "🚗", "color": "#3b82f6",
     "keywords": ["uber", "ola", "lyft", "taxi", "petrol", "fuel", "gas", "parking", "toll", "metro", "bus", "train", "rapido"]},
    {"name": "Groceries", "icon": "🛒", "color": "#22c55e",
     "keywords": ["grocery", "bigbasket", "blinkit", "zepto", "instamart", "supermarket", "vegetable", "fruit", "milk", "dmart"]},
    {"name": "Entertainment", "icon": "🎬", "color": "#a855f7",
     "keywords": ["netflix", "spotify", "hotstar", "prime video", "movie", "cinema", "gaming", "playstation", "xbox", "steam", "disney"]},
    {"name": "Bills & Utilities", "icon": "💡", "color": "#06b6d4",
     "keywords": ["electricity", "water", "gas bill", "internet", "broadband", "wifi", "phone", "mobile", "recharge", "postpaid", "jio", "airtel", "vi"]},
    {"name": "Health & Medical", "icon": "🏥", "color": "#ec4899",
     "keywords": ["pharmacy", "medical", "hospital", "doctor", "clinic", "medicine", "apollo", "practo", "1mg", "pharmeasy", "lab", "diagnostic"]},
    {"name": "Education", "icon": "📚", "color": "#8b5cf6",
     "keywords": ["udemy", "coursera", "school", "college", "tuition", "book", "education", "training", "course", "certification"]},
    {"name": "Subscriptions", "icon": "🔄", "color": "#14b8a6",
     "keywords": ["subscription", "membership", "premium", "plan", "renewal", "yearly", "monthly", "annual"]},
    {"name": "Travel", "icon": "✈️", "color": "#f97316",
     "keywords": ["flight", "hotel", "airbnb", "booking", "makemytrip", "goibibo", "irctc", "indigo", "air india", "travel", "trip", "resort"]},
    {"name": "Transfer", "icon": "🔄", "color": "#64748b",
     "keywords": ["transfer", "neft", "imps", "upi", "sent to", "paid to", "bank transfer"]},
    {"name": "EMI & Loans", "icon": "🏦", "color": "#dc2626",
     "keywords": ["emi", "loan", "installment", "credit", "bajaj", "hdfc loan", "personal loan", "home loan"]},
    {"name": "Insurance", "icon": "🛡️", "color": "#0d9488",
     "keywords": ["insurance", "lic", "policy", "premium", "health insurance", "term plan", "car insurance"]},
    {"name": "Salary & Income", "icon": "💰", "color": "#16a34a",
     "keywords": ["salary", "payroll", "income", "credited", "wage", "bonus", "refund", "cashback"]},
    {"name": "Uncategorized", "icon": "📦", "color": "#94a3b8", "keywords": []},
]


async def seed_categories(db: AsyncSession):
    """Seed default categories if none exist."""
    result = await db.execute(select(Category).limit(1))
    if result.scalar_one_or_none() is not None:
        return  # Categories already seeded

    for cat_data in DEFAULT_CATEGORIES:
        category = Category(**cat_data)
        db.add(category)
    await db.commit()
