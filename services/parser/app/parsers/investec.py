from __future__ import annotations

from typing import TYPE_CHECKING

if TYPE_CHECKING:
    import pdfplumber

from .base import BankParser
from ..schema import Statement


class InvestecParser(BankParser):
    """Investec Private Bank statements.
    Confirmed format from Investec API & Sage KB:
    - Date format: DD/MM/YYYY (PDF) or YYYY-MM-DD (API/CSV)
    - PDF columns: Posting Date | Value Date | Description | Debit | Credit | Balance
    - Has both posting date and value date; we use posting date
    - Transaction type field: "DEBIT" or "CREDIT" (API), separate columns in PDF
    - Running balance included
    - Card numbers masked: 402261xxxxxx0011
    """

    bank_id = "investec"
    display_name = "Investec"

    def detect(self, text: str) -> bool:
        lower = text.lower()
        return "investec private bank" in lower or "investec bank" in lower or "investec" in lower

    def parse(self, pages: list[pdfplumber.page.Page]) -> Statement:
        full_text = "\n".join(p.extract_text() or "" for p in pages)
        meta = self.extract_metadata(full_text)
        txns = self.parse_five_column_table(pages, opening_balance=meta["opening_balance"])

        return Statement(
            bank_id=self.bank_id,
            account_holder=meta["account_holder"],
            account_number_masked=meta["account_number"],
            opening_balance=meta["opening_balance"],
            closing_balance=meta["closing_balance"],
            transactions=txns,
        )
