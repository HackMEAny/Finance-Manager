import re
from datetime import datetime, date
from typing import List, Dict, Optional

try:
    import pdfplumber
except ImportError:
    pdfplumber = None


# Common date patterns in statements
DATE_PATTERNS = [
    r'\d{2}/\d{2}/\d{4}',   # DD/MM/YYYY
    r'\d{2}-\d{2}-\d{4}',   # DD-MM-YYYY
    r'\d{2}\s\w{3}\s\d{4}', # DD Mon YYYY
    r'\d{2}/\d{2}/\d{2}',   # DD/MM/YY
    r'\d{4}-\d{2}-\d{2}',   # YYYY-MM-DD
]

DATE_FORMATS = [
    "%d/%m/%Y", "%d-%m-%Y", "%d %b %Y", "%d/%m/%y", "%Y-%m-%d",
]

AMOUNT_PATTERN = r'[\d,]+\.?\d{0,2}'


def parse_date_str(date_str: str) -> Optional[date]:
    """Try to parse a date string."""
    date_str = date_str.strip()
    for fmt in DATE_FORMATS:
        try:
            return datetime.strptime(date_str, fmt).date()
        except ValueError:
            continue
    return None


def extract_merchant(description: str) -> str:
    """Extract a merchant name from description."""
    desc = description.strip()
    for prefix in ["UPI-", "UPI/", "POS ", "ATM ", "NEFT-", "IMPS-", "BIL/"]:
        if desc.upper().startswith(prefix):
            desc = desc[len(prefix):]
            break
    parts = re.split(r'[/\-|]', desc)
    merchant = parts[0].strip() if parts else desc
    return merchant[:100] if merchant else description[:100]


def parse_pdf(content: bytes) -> List[Dict]:
    """
    Parse a PDF bank statement/credit card bill.
    Extracts transactions using text analysis and regex patterns.
    """
    if pdfplumber is None:
        raise ImportError("pdfplumber is required for PDF parsing. Install with: pip install pdfplumber")

    transactions = []

    try:
        import io
        pdf = pdfplumber.open(io.BytesIO(content))
    except Exception as e:
        raise ValueError(f"Could not open PDF: {str(e)}")

    all_text_lines = []
    for page in pdf.pages:
        text = page.extract_text()
        if text:
            lines = text.split("\n")
            all_text_lines.extend(lines)

        # Also try extracting tables
        tables = page.extract_tables()
        for table in tables:
            for row in table:
                if row:
                    cleaned = [str(cell).strip() if cell else "" for cell in row]
                    txn = parse_table_row(cleaned)
                    if txn:
                        transactions.append(txn)

    # If no transactions from tables, try line-by-line parsing
    if not transactions:
        for line in all_text_lines:
            txn = parse_text_line(line)
            if txn:
                transactions.append(txn)

    pdf.close()
    return transactions


def parse_table_row(cells: List[str]) -> Optional[Dict]:
    """Try to extract a transaction from a table row."""
    if len(cells) < 3:
        return None

    txn_date = None
    description = ""
    amount = None
    txn_type = "debit"

    for cell in cells:
        if not cell:
            continue

        # Try to find a date
        if not txn_date:
            for pattern in DATE_PATTERNS:
                match = re.search(pattern, cell)
                if match:
                    txn_date = parse_date_str(match.group())
                    break

        # Find amounts (usually the last numeric cells)
        amount_match = re.fullmatch(r'-?\s*[\d,]+\.?\d{0,2}', cell.replace(",", "").strip() if cell else "")
        if not amount_match:
            cleaned = re.sub(r'[₹$,\s]', '', cell)
            try:
                val = float(cleaned)
                if val != 0:
                    amount = abs(val)
                    if val < 0 or "cr" in cell.lower():
                        txn_type = "credit"
                    else:
                        txn_type = "debit"
            except (ValueError, AttributeError):
                pass

    # Description is typically the longest text cell
    text_cells = [c for c in cells if c and not re.fullmatch(r'[\d,.\-₹$\s]+', c)]
    if text_cells:
        description = max(text_cells, key=len)

    if txn_date and amount and description:
        return {
            "date": txn_date,
            "description": description,
            "amount": amount,
            "transaction_type": txn_type,
            "merchant": extract_merchant(description),
            "raw_text": " | ".join(cells),
        }
    return None


def parse_text_line(line: str) -> Optional[Dict]:
    """Try to extract a transaction from a free-text line."""
    line = line.strip()
    if len(line) < 10:
        return None

    # Find date at beginning of line
    txn_date = None
    for pattern in DATE_PATTERNS:
        match = re.match(pattern, line)
        if match:
            txn_date = parse_date_str(match.group())
            if txn_date:
                line_remainder = line[match.end():].strip()
                break

    if not txn_date:
        return None

    # Find amount(s) — usually at end of line
    amounts = re.findall(r'[\d,]+\.\d{2}', line_remainder)
    if not amounts:
        return None

    # Last amount is usually the transaction amount
    amount_str = amounts[-1].replace(",", "")
    try:
        amount = float(amount_str)
    except ValueError:
        return None

    if amount == 0:
        return None

    # Description is the text between date and first amount
    first_amt_pos = line_remainder.find(amounts[0])
    description = line_remainder[:first_amt_pos].strip() if first_amt_pos > 0 else line_remainder

    # Clean up description
    description = re.sub(r'\s+', ' ', description).strip()
    if len(description) < 3:
        return None

    # Determine type: if there are two amounts, first=debit second=credit or vice versa
    txn_type = "debit"
    if "cr" in line.lower() or "credit" in line.lower():
        txn_type = "credit"

    return {
        "date": txn_date,
        "description": description,
        "amount": amount,
        "transaction_type": txn_type,
        "merchant": extract_merchant(description),
        "raw_text": line,
    }
