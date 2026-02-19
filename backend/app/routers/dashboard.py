from fastapi import APIRouter, Depends, Query
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, func, extract, case
from typing import Optional
from datetime import date, datetime, timedelta
from app.database import get_db
from app.models import Transaction, Category, Account, TransactionType
from app.schemas import SummaryResponse, CategoryBreakdown, MonthlyTrend, TopMerchant, AccountResponse

router = APIRouter(prefix="/api/dashboard", tags=["Dashboard"])


@router.get("/summary", response_model=SummaryResponse)
async def get_summary(
    date_from: Optional[date] = None,
    date_to: Optional[date] = None,
    account_id: Optional[int] = None,
    db: AsyncSession = Depends(get_db),
):
    """Get spending summary."""
    base_query = select(Transaction)
    if date_from:
        base_query = base_query.where(Transaction.date >= date_from)
    if date_to:
        base_query = base_query.where(Transaction.date <= date_to)
    if account_id:
        base_query = base_query.where(Transaction.account_id == account_id)

    # Total spent (debits)
    spent_q = select(func.coalesce(func.sum(Transaction.amount), 0)).where(
        Transaction.transaction_type == TransactionType.DEBIT
    )
    income_q = select(func.coalesce(func.sum(Transaction.amount), 0)).where(
        Transaction.transaction_type == TransactionType.CREDIT
    )
    count_q = select(func.count(Transaction.id))

    if date_from:
        spent_q = spent_q.where(Transaction.date >= date_from)
        income_q = income_q.where(Transaction.date >= date_from)
        count_q = count_q.where(Transaction.date >= date_from)
    if date_to:
        spent_q = spent_q.where(Transaction.date <= date_to)
        income_q = income_q.where(Transaction.date <= date_to)
        count_q = count_q.where(Transaction.date <= date_to)
    if account_id:
        spent_q = spent_q.where(Transaction.account_id == account_id)
        income_q = income_q.where(Transaction.account_id == account_id)
        count_q = count_q.where(Transaction.account_id == account_id)

    total_spent = (await db.execute(spent_q)).scalar() or 0
    total_income = (await db.execute(income_q)).scalar() or 0
    count = (await db.execute(count_q)).scalar() or 0
    avg = total_spent / count if count > 0 else 0

    # Top category by spend
    top_cat_q = (
        select(Category.name, func.sum(Transaction.amount).label("total"))
        .join(Transaction, Transaction.category_id == Category.id)
        .where(Transaction.transaction_type == TransactionType.DEBIT)
    )
    if date_from:
        top_cat_q = top_cat_q.where(Transaction.date >= date_from)
    if date_to:
        top_cat_q = top_cat_q.where(Transaction.date <= date_to)
    if account_id:
        top_cat_q = top_cat_q.where(Transaction.account_id == account_id)

    top_cat_q = top_cat_q.group_by(Category.name).order_by(func.sum(Transaction.amount).desc()).limit(1)
    top_cat = (await db.execute(top_cat_q)).first()

    return SummaryResponse(
        total_spent=round(total_spent, 2),
        total_income=round(total_income, 2),
        net=round(total_income - total_spent, 2),
        transaction_count=count,
        avg_transaction=round(avg, 2),
        top_category=top_cat[0] if top_cat else None,
        top_category_amount=round(top_cat[1], 2) if top_cat else 0,
    )


@router.get("/by-category", response_model=list[CategoryBreakdown])
async def spending_by_category(
    date_from: Optional[date] = None,
    date_to: Optional[date] = None,
    account_id: Optional[int] = None,
    db: AsyncSession = Depends(get_db),
):
    """Get spending breakdown by category."""
    query = (
        select(
            Category.name,
            Category.icon,
            Category.color,
            func.sum(Transaction.amount).label("total"),
            func.count(Transaction.id).label("count"),
        )
        .join(Transaction, Transaction.category_id == Category.id)
        .where(Transaction.transaction_type == TransactionType.DEBIT)
    )

    if date_from:
        query = query.where(Transaction.date >= date_from)
    if date_to:
        query = query.where(Transaction.date <= date_to)
    if account_id:
        query = query.where(Transaction.account_id == account_id)

    query = query.group_by(Category.name, Category.icon, Category.color).order_by(func.sum(Transaction.amount).desc())
    result = await db.execute(query)
    rows = result.all()

    grand_total = sum(r.total for r in rows) if rows else 1

    return [
        CategoryBreakdown(
            category=r.name,
            icon=r.icon,
            color=r.color,
            total=round(r.total, 2),
            count=r.count,
            percentage=round((r.total / grand_total) * 100, 1),
        )
        for r in rows
    ]


@router.get("/monthly-trend", response_model=list[MonthlyTrend])
async def monthly_trend(
    months: int = Query(12, ge=1, le=36),
    account_id: Optional[int] = None,
    db: AsyncSession = Depends(get_db),
):
    """Get monthly spending/income trend."""
    cutoff = date.today() - timedelta(days=months * 31)

    query = (
        select(
            func.to_char(Transaction.date, 'YYYY-MM').label("month"),
            func.sum(
                case(
                    (Transaction.transaction_type == TransactionType.DEBIT, Transaction.amount),
                    else_=0,
                )
            ).label("spent"),
            func.sum(
                case(
                    (Transaction.transaction_type == TransactionType.CREDIT, Transaction.amount),
                    else_=0,
                )
            ).label("income"),
        )
        .where(Transaction.date >= cutoff)
    )

    if account_id:
        query = query.where(Transaction.account_id == account_id)

    query = query.group_by(func.to_char(Transaction.date, 'YYYY-MM')).order_by(func.to_char(Transaction.date, 'YYYY-MM'))
    result = await db.execute(query)
    rows = result.all()

    return [
        MonthlyTrend(month=r.month, spent=round(r.spent, 2), income=round(r.income, 2))
        for r in rows
    ]


@router.get("/top-merchants", response_model=list[TopMerchant])
async def top_merchants(
    limit: int = Query(10, ge=1, le=50),
    date_from: Optional[date] = None,
    date_to: Optional[date] = None,
    account_id: Optional[int] = None,
    db: AsyncSession = Depends(get_db),
):
    """Get top merchants by spending."""
    query = (
        select(
            Transaction.merchant,
            func.sum(Transaction.amount).label("total"),
            func.count(Transaction.id).label("count"),
        )
        .where(Transaction.transaction_type == TransactionType.DEBIT)
        .where(Transaction.merchant.isnot(None))
        .where(Transaction.merchant != "")
    )

    if date_from:
        query = query.where(Transaction.date >= date_from)
    if date_to:
        query = query.where(Transaction.date <= date_to)
    if account_id:
        query = query.where(Transaction.account_id == account_id)

    query = query.group_by(Transaction.merchant).order_by(func.sum(Transaction.amount).desc()).limit(limit)
    result = await db.execute(query)
    rows = result.all()

    return [
        TopMerchant(merchant=r.merchant, total=round(r.total, 2), count=r.count)
        for r in rows
    ]


@router.get("/accounts", response_model=list[AccountResponse])
async def list_accounts(db: AsyncSession = Depends(get_db)):
    """List all accounts."""
    result = await db.execute(select(Account).order_by(Account.name))
    return result.scalars().all()
