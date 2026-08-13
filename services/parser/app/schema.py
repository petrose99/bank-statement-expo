from __future__ import annotations

from dataclasses import dataclass, field
from datetime import date
from decimal import Decimal


@dataclass
class Transaction:
    date: date
    description: str
    amount: Decimal
    debit: Decimal | None = None
    credit: Decimal | None = None
    balance: Decimal | None = None
    category: str = ""


@dataclass
class FieldWarning:
    field: str
    issue: str
    severity: str  # "error", "warning", "info"
    raw_value: str | None = None


@dataclass
class Statement:
    bank_id: str
    account_holder: str
    account_number_masked: str
    currency: str = "ZAR"
    period_start: date | None = None
    period_end: date | None = None
    opening_balance: Decimal | None = None
    closing_balance: Decimal | None = None
    reconciled: bool = False
    reconciliation_warnings: list[str] = field(default_factory=list)
    transactions: list[Transaction] = field(default_factory=list)
