import csv
import io
import re
from datetime import datetime, date
from typing import List, Dict, Optional


# Common date formats found in bank statements
DATE_FORMATS = [
    "%d/%m/%Y", "%d-%m-%Y", "%m/%d/%Y", "%Y-%m-%d",
    "%d %b %Y", "%d %B %Y", "%d/%m/%y", "%d-%m-%y",
    "%m/%d/%y", "%b %d, %Y", "%B %d, %Y",
]


def parse_date(date_str: str) -> Optional[date]:
    """Try to parse a date string using common formats."""
    date_str = date_str.strip()
    for fmt in DATE_FORMATS:
        try:
            return datetime.strptime(date_str, fmt).date()
        except ValueError:
            continue
    return None


def detect_columns(headers: List[str]) -> Dict[str, int]:
    """Auto-detect column indices from header names."""
    mapping = {}
    header_lower = [h.strip().lower() for h in headers]

    # Date column
    for i, h in enumerate(header_lower):
        if any(kw in h for kw in ["date", "txn date", "transaction date", "posting date", "value date"]):
            mapping["date"] = i
            break

    # Description / Narration
    for i, h in enumerate(header_lower):
        if any(kw in h for kw in ["description", "narration", "details", "particulars", "transaction details", "remarks"]):
            mapping["description"] = i
            break

    # Amount (single column)
    for i, h in enumerate(header_lower):
        if h in ["amount", "transaction amount", "txn amount"]:
            mapping["amount"] = i
            break

    # Debit column
    for i, h in enumerate(header_lower):
        if any(kw in h for kw in ["debit", "withdrawal", "dr", "debit amount"]):
            mapping["debit"] = i
            break

    # Credit column
    for i, h in enumerate(header_lower):
        if any(kw in h for kw in ["credit", "deposit", "cr", "credit amount"]):
            mapping["credit"] = i
            break

    return mapping


def clean_amount(val: str) -> Optional[float]:
    """Clean and parse an amount string."""
    if not val or not val.strip():
        return None
    val = val.strip()
    val = val.replace(",", "").replace("₹", "").replace("$", "").replace("INR", "").strip()
    val = re.sub(r'[^\d.\-]', '', val)
    try:
        return abs(float(val))
    except ValueError:
        return None


def parse_csv(content: bytes) -> List[Dict]:
    """
    Parse a CSV bank statement and extract transactions.
    Returns a list of dicts with keys: date, description, amount, transaction_type
    """
    transactions = []

    # Decode content
    try:
        text = content.decode("utf-8-sig")
    except UnicodeDecodeError:
        text = content.decode("latin-1")

    # Try to find the header row (skip preamble lines some banks add)
    lines = text.strip().split("\n")
    header_idx = 0
    for i, line in enumerate(lines):
        lower = line.lower()
        if any(kw in lower for kw in ["date", "narration", "description", "particulars", "transaction"]):
            header_idx = i
            break

    # Parse CSV from header onwards
    csv_text = "\n".join(lines[header_idx:])
    reader = csv.reader(io.StringIO(csv_text))
    rows = list(reader)

    if len(rows) < 2:
        return transactions

    headers = rows[0]
    col_map = detect_columns(headers)

    if "date" not in col_map:
        # Fallback: assume first column is date
        col_map["date"] = 0

    if "description" not in col_map:
        # Try second or third column
        col_map["description"] = min(1, len(headers) - 1)

    for row in rows[1:]:
        if len(row) < 2:
            continue

        # Parse date
        date_val = parse_date(row[col_map["date"]]) if col_map.get("date") is not None else None
        if not date_val:
            continue

        # Parse description
        desc = row[col_map.get("description", 1)].strip() if col_map.get("description") is not None and col_map["description"] < len(row) else ""
        if not desc:
            continue

        # Parse amount
        amount = None
        txn_type = "debit"

        if "amount" in col_map and col_map["amount"] < len(row):
            amount = clean_amount(row[col_map["amount"]])
            # Check if negative means credit
            raw_val = row[col_map["amount"]].strip().replace(",", "")
            if raw_val.startswith("-"):
                txn_type = "credit"
        elif "debit" in col_map or "credit" in col_map:
            debit_val = clean_amount(row[col_map["debit"]]) if "debit" in col_map and col_map["debit"] < len(row) else None
            credit_val = clean_amount(row[col_map["credit"]]) if "credit" in col_map and col_map["credit"] < len(row) else None

            if debit_val and debit_val > 0:
                amount = debit_val
                txn_type = "debit"
            elif credit_val and credit_val > 0:
                amount = credit_val
                txn_type = "credit"

        if amount is None or amount == 0:
            continue

        transactions.append({
            "date": date_val,
            "description": desc,
            "amount": amount,
            "transaction_type": txn_type,
            "merchant": extract_merchant(desc),
            "raw_text": " | ".join(row),
        })

    return transactions


def extract_merchant(description: str) -> str:
    """Extract a merchant name from the transaction description."""
    desc = description.strip()
    # Remove common prefixes
    for prefix in ["UPI-", "UPI/", "POS ", "ATM ", "NEFT-", "IMPS-", "BIL/", "NFS/", "VIS/", "POS/", "ACH/"]:
        if desc.upper().startswith(prefix):
            desc = desc[len(prefix):]
            break

    # Take first meaningful segment
    parts = re.split(r'[/\-|]', desc)
    merchant = parts[0].strip() if parts else desc
    # Limit length
    return merchant[:100] if merchant else description[:100]
