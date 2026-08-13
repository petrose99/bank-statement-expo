from __future__ import annotations

from typing import TYPE_CHECKING

if TYPE_CHECKING:
    import pdfplumber

from .base import BankParser
from ..schema import Statement


class AfricanBankParser(BankParser):
    """African Bank (MyWORLD account) statements.
    Confirmed format from Accounter & Scribd sample (doc 950435961):
    - Date format: DD/MM/YYYY
    - Columns: Date | Description | Debit | Credit | Balance
    - Running balance included
    - Account types: savings, fixed deposit, credit accounts
    - Statement title includes 'African Bank Statement Summary'
    - Includes opening balance, total deposits, total payments/withdrawals, closing balance
    - Sample showed: opening R775.17, deposits R77,696.85, closing R22,344.98
    """

    bank_id = "african_bank"
    display_name = "African Bank"

    def detect(self, text: str) -> bool:
        lower = text.lower()
        return "african bank" in lower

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
