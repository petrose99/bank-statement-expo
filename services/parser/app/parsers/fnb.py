from __future__ import annotations

import re
from datetime import date
from decimal import Decimal
from typing import TYPE_CHECKING

if TYPE_CHECKING:
    import pdfplumber

from .base import BankParser
from ..schema import Statement, Transaction

MONTH_NAMES = ("Jan", "Feb", "Mar", "Apr", "May", "Jun",
               "Jul", "Aug", "Sep", "Oct", "Nov", "Dec")

REGEX_MONEY = r"\b[\d,]+\.\d{2}(?:Cr)?\b"

REGEX_TRANSACTION_ROW = (
    r"^\s*(\d{2})\s+([A-Z][a-z]{2})"
    r"(.*?(?!\.\d{2}(?:Cr)?\b))"
    rf"({REGEX_MONEY})"
    r"\s+"
    rf"({REGEX_MONEY})"
    rf"(?:\s+({REGEX_MONEY}))?\s*?$"
)


def _parse_fnb_amount(raw: str | None) -> Decimal:
    """FNB convention: bare number = debit (negative), 'Cr' suffix = credit (positive)."""
    if raw is None:
        return Decimal("0.00")
    clean = raw.replace(",", "").replace(" ", "")
    if "Cr" in clean:
        return Decimal(clean.replace("Cr", ""))
    return -Decimal(clean)


class FNBParser(BankParser):
    """FNB statements use DD MMM dates (no year on each row), Amount+Balance+Fee columns,
    'Cr' suffix for credits, bare amounts for debits."""

    bank_id = "fnb"
    display_name = "FNB"

    def detect(self, text: str) -> bool:
        lower = text.lower()
        return "first national bank" in lower or "fnb" in lower

    def parse(self, pages: list[pdfplumber.page.Page]) -> Statement:
        full_text = "\n".join(p.extract_text() or "" for p in pages)

        opening = self._extract_fnb_balance(full_text, "Opening")
        closing = self._extract_fnb_balance(full_text, "Closing")
        account_holder = self.extract_field(
            full_text, r"(?:Account\s*Holder|Name)\s*[:\-]?\s*(.+)"
        ) or "Unknown"
        account_number = self.mask_account(
            self.extract_field(
                full_text, r"(?:Account\s*(?:Number|No\.?))\s*[:\-]?\s*([\d\s\*xX]+)"
            ) or ""
        )

        current_year = self._extract_statement_year(full_text)
        current_month_name: str | None = None
        transactions: list[Transaction] = []

        for page in pages:
            text = page.extract_text() or ""
            for row in text.split("\n"):
                m = re.match(REGEX_TRANSACTION_ROW, row.strip())
                if not m:
                    continue

                raw_day, raw_month, raw_desc, raw_amt, raw_balance, raw_fee = m.groups()
                month_name = raw_month.strip()

                if current_month_name is not None:
                    prev_idx = MONTH_NAMES.index(current_month_name)
                    curr_idx = MONTH_NAMES.index(month_name)
                    if curr_idx < prev_idx:
                        current_year += 1
                current_month_name = month_name

                month_num = MONTH_NAMES.index(month_name) + 1
                txn_date = date(current_year, month_num, int(raw_day))

                amount = _parse_fnb_amount(raw_amt)
                balance = _parse_fnb_amount(raw_balance)
                # Balance is always positive in FNB; re-parse as unsigned
                balance_unsigned = Decimal(raw_balance.replace(",", "").replace(" ", "").replace("Cr", ""))

                transactions.append(Transaction(
                    date=txn_date,
                    description=raw_desc.strip() or "Unknown",
                    amount=amount,
                    debit=abs(amount) if amount < 0 else None,
                    credit=amount if amount > 0 else None,
                    balance=balance_unsigned,
                ))

        return Statement(
            bank_id=self.bank_id,
            account_holder=account_holder,
            account_number_masked=account_number,
            opening_balance=opening,
            closing_balance=closing,
            transactions=transactions,
        )

    @staticmethod
    def _extract_fnb_balance(text: str, label: str) -> Decimal | None:
        m = re.search(
            rf"{label}\s+Balance\s+(?:ZAR|LSL|R|M|L)?\s*([\d,]+\.\d{{2}}\s*(?:Cr)?)\b", text, re.IGNORECASE
        )
        if not m:
            return None
        raw = m.group(1).replace(",", "").replace(" ", "").replace("Cr", "")
        return Decimal(raw)

    @staticmethod
    def _extract_statement_year(text: str) -> int:
        m = re.search(
            r"Statement\s+Period\s*[:\-]?\s*\d{2}\s+[a-zA-Z]{3,}\s+(\d{4})", text
        )
        if m:
            return int(m.group(1))
        m = re.search(r"\b(20\d{2})\b", text)
        return int(m.group(1)) if m else 2024
