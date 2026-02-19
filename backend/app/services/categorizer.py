from typing import List, Optional, Dict
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from app.models import Category


async def categorize_transactions(
    transactions: List[Dict],
    db: AsyncSession
) -> List[Dict]:
    """
    Auto-categorize transactions by matching description keywords
    against category keyword lists.
    """
    # Load all categories with keywords
    result = await db.execute(select(Category))
    categories = result.scalars().all()

    # Build keyword -> category_id lookup
    keyword_map: Dict[str, int] = {}
    uncategorized_id: Optional[int] = None

    for cat in categories:
        if cat.name == "Uncategorized":
            uncategorized_id = cat.id
        if cat.keywords:
            for kw in cat.keywords:
                keyword_map[kw.lower()] = cat.id

    # Categorize each transaction
    for txn in transactions:
        desc_lower = txn.get("description", "").lower()
        merchant_lower = txn.get("merchant", "").lower()
        search_text = f"{desc_lower} {merchant_lower}"

        matched_id = None
        # Try longest keywords first for better matching
        sorted_keywords = sorted(keyword_map.keys(), key=len, reverse=True)
        for kw in sorted_keywords:
            if kw in search_text:
                matched_id = keyword_map[kw]
                break

        txn["category_id"] = matched_id if matched_id else uncategorized_id

    return transactions
