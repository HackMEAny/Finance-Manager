from pydantic import BaseModel
from typing import Optional, List
from datetime import date, datetime
from app.models import AccountType, TransactionType


# ─── Account ───────────────────────────────────────────────
class AccountCreate(BaseModel):
    name: str
    account_type: AccountType = AccountType.BANK_ACCOUNT
    description: Optional[str] = None


class AccountResponse(BaseModel):
    id: int
    name: str
    account_type: AccountType
    description: Optional[str]
    created_at: datetime

    class Config:
        from_attributes = True


# ─── Category ──────────────────────────────────────────────
class CategoryCreate(BaseModel):
    name: str
    icon: str = "📦"
    color: str = "#6366f1"
    keywords: List[str] = []


class CategoryUpdate(BaseModel):
    name: Optional[str] = None
    icon: Optional[str] = None
    color: Optional[str] = None
    keywords: Optional[List[str]] = None


class CategoryResponse(BaseModel):
    id: int
    name: str
    icon: str
    color: str
    keywords: List[str]

    class Config:
        from_attributes = True


# ─── Transaction ───────────────────────────────────────────
class TransactionCreate(BaseModel):
    account_id: int
    category_id: Optional[int] = None
    date: date
    description: str
    amount: float
    transaction_type: TransactionType = TransactionType.DEBIT
    merchant: Optional[str] = None


class TransactionUpdate(BaseModel):
    category_id: Optional[int] = None
    description: Optional[str] = None
    amount: Optional[float] = None
    merchant: Optional[str] = None
    transaction_type: Optional[TransactionType] = None


class TransactionResponse(BaseModel):
    id: int
    account_id: int
    category_id: Optional[int]
    date: date
    description: str
    amount: float
    transaction_type: TransactionType
    merchant: Optional[str]
    created_at: datetime
    category_name: Optional[str] = None
    category_icon: Optional[str] = None
    category_color: Optional[str] = None
    account_name: Optional[str] = None

    class Config:
        from_attributes = True


# ─── Upload ────────────────────────────────────────────────
class UploadResponse(BaseModel):
    id: int
    account_id: int
    filename: str
    file_type: str
    transaction_count: int
    uploaded_at: datetime

    class Config:
        from_attributes = True


# ─── Dashboard ─────────────────────────────────────────────
class SummaryResponse(BaseModel):
    total_spent: float
    total_income: float
    net: float
    transaction_count: int
    avg_transaction: float
    top_category: Optional[str] = None
    top_category_amount: float = 0


class CategoryBreakdown(BaseModel):
    category: str
    icon: str
    color: str
    total: float
    count: int
    percentage: float


class MonthlyTrend(BaseModel):
    month: str
    spent: float
    income: float


class TopMerchant(BaseModel):
    merchant: str
    total: float
    count: int
