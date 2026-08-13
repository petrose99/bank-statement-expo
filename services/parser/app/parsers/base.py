from __future__ import annotations

import re
from abc import ABC, abstractmethod
from datetime import date, datetime
from decimal import Decimal, InvalidOperation
from typing import TYPE_CHECKING

if TYPE_CHECKING:
    import pdfplumber

from ..schema import Statement, Transaction

CURRENCY_NOISE_RE = re.compile(
    r"^(?:(?:ZAR|LSL|R|M|L)?\s*[-(]?[\d,]+\.\d{2}\)?(?:\s*[CD]r)?[\s,.-]*)+$",
    re.IGNORECASE,
)


class BankParser(ABC):
    bank_id: str
    country: str = "ZA"
    display_name: str = ""

    @abstractmethod
    def detect(self, text: str) -> bool:
        ...

    @abstractmethod
    def parse(self, pages: list[pdfplumber.page.Page]) -> Statement:
        ...

    # ── shared helpers ──

    SA_DATE_PATTERNS = [
        (re.compile(r"\d{2}/\d{2}/\d{4}"), "%d/%m/%Y"),
        (re.compile(r"\d{4}/\d{2}/\d{2}"), "%Y/%m/%d"),
        (re.compile(r"\d{2}-\d{2}-\d{4}"), "%d-%m-%Y"),
        (re.compile(r"\d{2}\s\w{3}\s\d{4}"), "%d %b %Y"),
        (re.compile(r"\d{2}\s\w{3}\s\d{2}(?!\d)"), "%d %b %y"),
    ]

    @staticmethod
    def parse_date(text: str) -> date | None:
        text = text.strip()
        for pattern, fmt in BankParser.SA_DATE_PATTERNS:
            m = pattern.match(text)
            if m:
                try:
                    return datetime.strptime(m.group(), fmt).date()
                except ValueError:
                    continue
        return None

    @staticmethod
    def parse_amount(text: str) -> Decimal | None:
        text = text.strip()
        if not text or text == "-":
            return None
        negative = False
        if text.endswith("Dr") or text.endswith("DR"):
            negative = True
            text = text[:-2].strip()
        elif text.endswith("Cr") or text.endswith("CR"):
            text = text[:-2].strip()
        text = re.sub(r"^([-+(]*)\s*(?:ZAR|LSL|R|M|L)\s*", r"\1", text, flags=re.IGNORECASE)
        text = text.replace(" ", "").replace(",", "")
        if text.startswith("(") and text.endswith(")"):
            negative = True
            text = text[1:-1]
        if text.startswith("-"):
            negative = True
            text = text[1:]
        try:
            val = Decimal(text)
            return -val if negative else val
        except InvalidOperation:
            return None

    @staticmethod
    def extract_field(text: str, pattern: str) -> str | None:
        m = re.search(pattern, text, re.IGNORECASE)
        return m.group(1).strip() if m else None

    @staticmethod
    def extract_balance(text: str, pattern: str) -> Decimal | None:
        m = re.search(pattern, text, re.IGNORECASE)
        if not m:
            return None
        return BankParser.parse_amount(m.group(1))

    @staticmethod
    def mask_account(acc: str) -> str:
        digits = re.sub(r"\D", "", acc)
        if len(digits) <= 4:
            return digits
        return "****" + digits[-4:]

    def parse_five_column_table(
        self,
        pages: list[pdfplumber.page.Page],
        date_parser: staticmethod | None = None,
        opening_balance: Decimal | None = None,
    ) -> list[Transaction]:
        """Parse the common SA bank 5-column table: Date | Description | Debit | Credit | Balance.

        Works by splitting each line and trying to identify date-led rows with
        trailing numeric columns. Multi-line descriptions are merged into the
        previous transaction.
        """
        parse_dt = date_parser or self.parse_date
        txns: list[Transaction] = []
        pending_desc: str | None = None
        initial_balance = opening_balance

        for page in pages:
            text = page.extract_text() or ""
            for line in text.split("\n"):
                line = line.strip()
                if not line:
                    continue

                dt = parse_dt(line[:15])
                if dt is None:
                    if txns and pending_desc is None:
                        clean = line.strip()
                        if clean and not CURRENCY_NOISE_RE.match(clean):
                            txns[-1] = Transaction(
                                date=txns[-1].date,
                                description=f"{txns[-1].description} {clean}",
                                amount=txns[-1].amount,
                                debit=txns[-1].debit,
                                credit=txns[-1].credit,
                                balance=txns[-1].balance,
                            )
                    continue

                lower_line = line.lower()
                if any(kw in lower_line for kw in ("opening balance", "closing balance", "brought forward", "carried forward")):
                    continue

                nums = re.findall(r"-?[\d,]+\.\d{2}", line)
                if not nums:
                    continue

                desc_end = line.find(nums[0])
                date_str_len = len(line[:15].split()[0]) if line[:15].split() else 10
                maybe_second = line[date_str_len:15].strip()
                if maybe_second:
                    date_str_len = line.index(maybe_second[0], date_str_len)
                    raw_desc = line[date_str_len:desc_end].strip()
                else:
                    raw_desc = line[date_str_len:desc_end].strip()

                if not raw_desc:
                    raw_desc = line[10:desc_end].strip()

                debit: Decimal | None = None
                credit: Decimal | None = None
                balance: Decimal | None = None

                if len(nums) >= 3:
                    debit = self.parse_amount(nums[0])
                    credit = self.parse_amount(nums[1])
                    balance = self.parse_amount(nums[2])
                elif len(nums) == 2:
                    amt = self.parse_amount(nums[0])
                    balance = self.parse_amount(nums[1])
                    if amt is not None and amt < 0:
                        debit = abs(amt)
                    elif amt is not None:
                        prev_bal = txns[-1].balance if txns else initial_balance
                        if prev_bal is not None and balance is not None and balance < prev_bal:
                            debit = amt
                        elif prev_bal is not None and balance is not None and balance > prev_bal:
                            credit = amt
                        else:
                            credit = amt
                elif len(nums) == 1:
                    amt = self.parse_amount(nums[0])
                    if amt is not None and amt < 0:
                        debit = abs(amt)
                    elif amt is not None:
                        credit = amt

                if debit and not credit:
                    amount = -debit
                elif credit and not debit:
                    amount = credit
                elif debit:
                    amount = -debit
                else:
                    amount = Decimal("0")

                txns.append(Transaction(
                    date=dt,
                    description=raw_desc,
                    amount=amount,
                    debit=debit,
                    credit=credit,
                    balance=balance,
                ))

        return txns

    def extract_metadata(self, full_text: str) -> dict:
        """Extract common metadata fields from statement text."""
        return {
            "account_holder": (
                self.extract_field(full_text, r"(?:Account\s*Holder|Account\s*Name|Name)\s*[:\-]?\s*(.+)")
                or self.extract_field(full_text, r"(?:Mr|Mrs|Ms|Dr)\s+([A-Z][a-z]+(?:\s+[A-Z][a-z]+)+)")
                or "Unknown"
            ),
            "account_number": self.mask_account(
                self.extract_field(full_text, r"(?:Account\s*(?:Number|No\.?))\s*[:\-]?\s*([\d\s\*xX]+)") or ""
            ),
            "opening_balance": (
                self.extract_balance(full_text, r"(?:Opening|Begin(?:ning)?)\s*Balance\s*[:\-]?\s*(?:ZAR|LSL|R|M|L)?\s*([\d,.\s]+)")
            ),
            "closing_balance": (
                self.extract_balance(full_text, r"(?:Closing|End(?:ing)?)\s*Balance\s*[:\-]?\s*(?:ZAR|LSL|R|M|L)?\s*([\d,.\s]+)")
            ),
        }
