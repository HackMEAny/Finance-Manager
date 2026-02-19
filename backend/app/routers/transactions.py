from fastapi import APIRouter, Depends, Query, HTTPException
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, func, delete
from sqlalchemy.orm import selectinload
from typing import Optional
from datetime import date
from app.database import get_db
from app.models import Transaction, Category, Account
from app.schemas import TransactionResponse, TransactionUpdate

router = APIRouter(prefix="/api/transactions", tags=["Transactions"])


@router.get("/", response_model=list[TransactionResponse])
async def list_transactions(
    skip: int = Query(0, ge=0),
    limit: int = Query(50, ge=1, le=200),
    category_id: Optional[int] = None,
    account_id: Optional[int] = None,
    date_from: Optional[date] = None,
    date_to: Optional[date] = None,
    search: Optional[str] = None,
    min_amount: Optional[float] = None,
    max_amount: Optional[float] = None,
    transaction_type: Optional[str] = None,
    sort_by: str = Query("date", regex="^(date|amount|description)$"),
    sort_order: str = Query("desc", regex="^(asc|desc)$"),
    db: AsyncSession = Depends(get_db),
):
    """List transactions with filtering, search, and pagination."""
    query = select(Transaction).options(
        selectinload(Transaction.category),
        selectinload(Transaction.account),
    )

    if category_id is not None:
        query = query.where(Transaction.category_id == category_id)
    if account_id is not None:
        query = query.where(Transaction.account_id == account_id)
    if date_from:
        query = query.where(Transaction.date >= date_from)
    if date_to:
        query = query.where(Transaction.date <= date_to)
    if search:
        query = query.where(
            Transaction.description.ilike(f"%{search}%") |
            Transaction.merchant.ilike(f"%{search}%")
        )
    if min_amount is not None:
        query = query.where(Transaction.amount >= min_amount)
    if max_amount is not None:
        query = query.where(Transaction.amount <= max_amount)
    if transaction_type:
        query = query.where(Transaction.transaction_type == transaction_type)

    # Sorting
    sort_col = getattr(Transaction, sort_by, Transaction.date)
    if sort_order == "desc":
        query = query.order_by(sort_col.desc())
    else:
        query = query.order_by(sort_col.asc())

    query = query.offset(skip).limit(limit)
    result = await db.execute(query)
    transactions = result.scalars().all()

    return [
        TransactionResponse(
            id=t.id,
            account_id=t.account_id,
            category_id=t.category_id,
            date=t.date,
            description=t.description,
            amount=t.amount,
            transaction_type=t.transaction_type,
            merchant=t.merchant,
            created_at=t.created_at,
            category_name=t.category.name if t.category else None,
            category_icon=t.category.icon if t.category else None,
            category_color=t.category.color if t.category else None,
            account_name=t.account.name if t.account else None,
        )
        for t in transactions
    ]


@router.get("/count")
async def transaction_count(
    category_id: Optional[int] = None,
    account_id: Optional[int] = None,
    date_from: Optional[date] = None,
    date_to: Optional[date] = None,
    search: Optional[str] = None,
    transaction_type: Optional[str] = None,
    db: AsyncSession = Depends(get_db),
):
    """Get total count matching current filters."""
    query = select(func.count(Transaction.id))
    if category_id is not None:
        query = query.where(Transaction.category_id == category_id)
    if account_id is not None:
        query = query.where(Transaction.account_id == account_id)
    if date_from:
        query = query.where(Transaction.date >= date_from)
    if date_to:
        query = query.where(Transaction.date <= date_to)
    if search:
        query = query.where(
            Transaction.description.ilike(f"%{search}%") |
            Transaction.merchant.ilike(f"%{search}%")
        )
    if transaction_type:
        query = query.where(Transaction.transaction_type == transaction_type)

    result = await db.execute(query)
    return {"count": result.scalar()}


@router.put("/{txn_id}", response_model=TransactionResponse)
async def update_transaction(
    txn_id: int,
    update: TransactionUpdate,
    db: AsyncSession = Depends(get_db),
):
    """Update a transaction (category, description, etc.)."""
    result = await db.execute(
        select(Transaction).options(
            selectinload(Transaction.category),
            selectinload(Transaction.account),
        ).where(Transaction.id == txn_id)
    )
    txn = result.scalar_one_or_none()
    if not txn:
        raise HTTPException(404, "Transaction not found")

    if update.category_id is not None:
        txn.category_id = update.category_id
    if update.description is not None:
        txn.description = update.description
    if update.amount is not None:
        txn.amount = update.amount
    if update.merchant is not None:
        txn.merchant = update.merchant
    if update.transaction_type is not None:
        txn.transaction_type = update.transaction_type

    await db.flush()
    await db.refresh(txn, ["category", "account"])

    return TransactionResponse(
        id=txn.id,
        account_id=txn.account_id,
        category_id=txn.category_id,
        date=txn.date,
        description=txn.description,
        amount=txn.amount,
        transaction_type=txn.transaction_type,
        merchant=txn.merchant,
        created_at=txn.created_at,
        category_name=txn.category.name if txn.category else None,
        category_icon=txn.category.icon if txn.category else None,
        category_color=txn.category.color if txn.category else None,
        account_name=txn.account.name if txn.account else None,
    )


@router.delete("/{txn_id}")
async def delete_transaction(txn_id: int, db: AsyncSession = Depends(get_db)):
    """Delete a transaction."""
    result = await db.execute(select(Transaction).where(Transaction.id == txn_id))
    txn = result.scalar_one_or_none()
    if not txn:
        raise HTTPException(404, "Transaction not found")
    await db.delete(txn)
    return {"detail": "Transaction deleted"}


@router.delete("/")
async def delete_all_transactions(db: AsyncSession = Depends(get_db)):
    """Delete all transactions."""
    await db.execute(delete(Transaction))
    return {"detail": "All transactions deleted"}
