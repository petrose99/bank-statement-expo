from __future__ import annotations

import base64
import io
import json
import os
from dataclasses import dataclass, field
from datetime import date
from decimal import Decimal

import httpx
from PIL import Image

from .schema import Statement, Transaction

GEMINI_API_KEY = os.getenv("GEMINI_API_KEY", "")
VISION_MODEL = os.getenv("VISION_MODEL", "gemini-2.0-flash")
GEMINI_API_URL = "https://generativelanguage.googleapis.com/v1beta/models/{model}:generateContent"

EXTRACTION_PROMPT = """\
You are a bank statement data extractor. Analyze the provided bank statement image(s) and extract structured data.

Return a JSON object with this exact structure:
{
  "account_holder": {"value": "...", "confidence": 0.0-1.0},
  "account_number": {"value": "...", "confidence": 0.0-1.0},
  "bank_name": {"value": "...", "confidence": 0.0-1.0},
  "currency": {"value": "ZAR or LSL", "confidence": 0.0-1.0},
  "period_start": {"value": "YYYY-MM-DD", "confidence": 0.0-1.0},
  "period_end": {"value": "YYYY-MM-DD", "confidence": 0.0-1.0},
  "opening_balance": {"value": "0.00", "confidence": 0.0-1.0},
  "closing_balance": {"value": "0.00", "confidence": 0.0-1.0},
  "transactions": [
    {
      "date": {"value": "YYYY-MM-DD", "confidence": 0.0-1.0},
      "description": {"value": "...", "confidence": 0.0-1.0},
      "amount": {"value": "-100.00 for debits, 100.00 for credits", "confidence": 0.0-1.0},
      "debit": {"value": "100.00 or null", "confidence": 0.0-1.0},
      "credit": {"value": "100.00 or null", "confidence": 0.0-1.0},
      "balance": {"value": "1234.56 or null", "confidence": 0.0-1.0}
    }
  ]
}

Rules:
- Use negative amounts for debits, positive for credits
- Dates must be in YYYY-MM-DD format
- Amounts must be plain numbers without currency symbols
- Set confidence 0.0-1.0 based on how clearly you can read each field
- If a field is illegible or missing, set value to null and confidence to 0.0
- For South African and Lesotho banks, assume DD/MM/YYYY date format unless clearly otherwise
- Lesotho banks may use LSL (loti) or ZAR (rand) — read the currency from the statement
- Return ONLY valid JSON, no other text
"""


@dataclass
class VisionResult:
    statement: Statement
    field_confidences: dict[str, float] = field(default_factory=dict)


def _image_to_base64(img: Image.Image) -> str:
    buf = io.BytesIO()
    img.save(buf, format="PNG")
    return base64.b64encode(buf.getvalue()).decode("ascii")


def _parse_date(val: str | None) -> date | None:
    if not val:
        return None
    try:
        return date.fromisoformat(val)
    except (ValueError, TypeError):
        return None


def _parse_decimal(val: str | None) -> Decimal | None:
    if val is None:
        return None
    try:
        return Decimal(str(val))
    except Exception:
        return None


def _mask_account(acc: str) -> str:
    import re
    digits = re.sub(r"\D", "", acc)
    if len(digits) <= 4:
        return digits
    return "****" + digits[-4:]


def extract_via_vision(
    images: list[Image.Image], bank_hint: str | None = None
) -> VisionResult:
    prompt = EXTRACTION_PROMPT
    if bank_hint and bank_hint != "generic":
        prompt += f"\nHint: This appears to be a {bank_hint} bank statement."

    parts: list[dict] = []
    for img in images:
        b64 = _image_to_base64(img)
        parts.append({"inline_data": {"mime_type": "image/png", "data": b64}})
    parts.append({"text": prompt})

    url = GEMINI_API_URL.format(model=VISION_MODEL)
    resp = httpx.post(
        url,
        params={"key": GEMINI_API_KEY},
        json={"contents": [{"parts": parts}]},
        timeout=120.0,
    )
    resp.raise_for_status()

    result = resp.json()
    raw_text = result["candidates"][0]["content"]["parts"][0]["text"]
    start = raw_text.find("{")
    end = raw_text.rfind("}") + 1
    data = json.loads(raw_text[start:end])

    field_confidences: dict[str, float] = {}

    def _extract_field(d: dict, key: str) -> tuple:
        entry = d.get(key, {})
        if isinstance(entry, dict):
            field_confidences[key] = entry.get("confidence", 0.0)
            return entry.get("value")
        return entry

    account_holder = _extract_field(data, "account_holder") or "Unknown"
    account_number = _extract_field(data, "account_number") or ""
    currency = _extract_field(data, "currency") or "ZAR"
    period_start = _parse_date(_extract_field(data, "period_start"))
    period_end = _parse_date(_extract_field(data, "period_end"))
    opening_balance = _parse_decimal(_extract_field(data, "opening_balance"))
    closing_balance = _parse_decimal(_extract_field(data, "closing_balance"))

    transactions: list[Transaction] = []
    for txn_data in data.get("transactions", []):
        txn_confidences: dict[str, float] = {}
        for k in ["date", "description", "amount", "debit", "credit", "balance"]:
            entry = txn_data.get(k, {})
            if isinstance(entry, dict):
                txn_confidences[k] = entry.get("confidence", 0.0)
                txn_data[k] = entry.get("value")

        avg_txn_conf = (
            sum(txn_confidences.values()) / len(txn_confidences)
            if txn_confidences else 0.0
        )
        field_confidences[f"transaction_{len(transactions)}"] = avg_txn_conf

        dt = _parse_date(txn_data.get("date"))
        if dt is None:
            continue

        amount = _parse_decimal(txn_data.get("amount")) or Decimal("0")
        debit = _parse_decimal(txn_data.get("debit"))
        credit = _parse_decimal(txn_data.get("credit"))
        balance = _parse_decimal(txn_data.get("balance"))

        transactions.append(Transaction(
            date=dt,
            description=txn_data.get("description") or "",
            amount=amount,
            debit=debit,
            credit=credit,
            balance=balance,
        ))

    bank_name = _extract_field(data, "bank_name") or bank_hint or "generic"

    stmt = Statement(
        bank_id=bank_name.lower().replace(" ", "_"),
        account_holder=account_holder,
        account_number_masked=_mask_account(account_number),
        currency=currency,
        period_start=period_start,
        period_end=period_end,
        opening_balance=opening_balance,
        closing_balance=closing_balance,
        transactions=transactions,
    )

    return VisionResult(statement=stmt, field_confidences=field_confidences)
