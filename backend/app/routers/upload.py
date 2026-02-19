from fastapi import APIRouter, Depends, UploadFile, File, Form, HTTPException
from sqlalchemy.ext.asyncio import AsyncSession
from app.database import get_db
from app.models import Account, Transaction, Upload, TransactionType, AccountType
from app.schemas import UploadResponse
from app.services.parser_csv import parse_csv
from app.services.parser_pdf import parse_pdf
from app.services.categorizer import categorize_transactions
from sqlalchemy import select

router = APIRouter(prefix="/api/upload", tags=["Upload"])


@router.post("/", response_model=UploadResponse)
async def upload_statement(
    file: UploadFile = File(...),
    account_name: str = Form("Default Account"),
    account_type: str = Form("bank_account"),
    db: AsyncSession = Depends(get_db),
):
    """Upload a bank statement (PDF or CSV) and parse transactions."""
    # Validate file type
    filename = file.filename or "unknown"
    ext = filename.rsplit(".", 1)[-1].lower() if "." in filename else ""
    if ext not in ("csv", "pdf"):
        raise HTTPException(status_code=400, detail="Only CSV and PDF files are supported.")

    content = await file.read()
    if not content:
        raise HTTPException(status_code=400, detail="Empty file uploaded.")

    # Get or create account
    result = await db.execute(select(Account).where(Account.name == account_name))
    account = result.scalar_one_or_none()
    if not account:
        try:
            acct_type = AccountType(account_type)
        except ValueError:
            acct_type = AccountType.BANK_ACCOUNT
        account = Account(name=account_name, account_type=acct_type)
        db.add(account)
        await db.flush()

    # Parse the file
    try:
        if ext == "csv":
            raw_transactions = parse_csv(content)
        else:
            raw_transactions = parse_pdf(content)
    except Exception as e:
        raise HTTPException(status_code=422, detail=f"Failed to parse file: {str(e)}")

    if not raw_transactions:
        raise HTTPException(status_code=422, detail="No transactions found in the uploaded file. Check the file format.")

    # Auto-categorize
    categorized = await categorize_transactions(raw_transactions, db)

    # Save transactions
    count = 0
    for txn_data in categorized:
        txn = Transaction(
            account_id=account.id,
            category_id=txn_data.get("category_id"),
            date=txn_data["date"],
            description=txn_data["description"],
            amount=txn_data["amount"],
            transaction_type=TransactionType(txn_data["transaction_type"]),
            merchant=txn_data.get("merchant"),
            raw_text=txn_data.get("raw_text"),
        )
        db.add(txn)
        count += 1

    # Save upload record
    upload = Upload(
        account_id=account.id,
        filename=filename,
        file_type=ext,
        transaction_count=count,
    )
    db.add(upload)
    await db.flush()

    return UploadResponse(
        id=upload.id,
        account_id=account.id,
        filename=filename,
        file_type=ext,
        transaction_count=count,
        uploaded_at=upload.uploaded_at,
    )


@router.get("/history", response_model=list[UploadResponse])
async def upload_history(db: AsyncSession = Depends(get_db)):
    """Get upload history."""
    result = await db.execute(
        select(Upload).order_by(Upload.uploaded_at.desc()).limit(50)
    )
    return result.scalars().all()
