from __future__ import annotations

from typing import TYPE_CHECKING

if TYPE_CHECKING:
    import pdfplumber

from .base import BankParser
from ..schema import Statement


class TymeBankParser(BankParser):
    """TymeBank (EveryDay / GoalSave) statements.
    Confirmed format from Accounter & Scribd samples:
    - Date format: DD/MM/YYYY
    - Columns: Date | Description | Debit | Credit | Balance
    - Also described as: Date | Description | Money Out | Money In | Balance
    - Running balance included
    - Includes bank charges and fee line items
    - Layout can vary by account type (EveryDay, GoalSave)
    - Statements titled 'TymeBank Personal Bank Statement'
    """

    bank_id = "tymebank"
    display_name = "TymeBank"

    def detect(self, text: str) -> bool:
        lower = text.lower()
        return "tymebank" in lower or "tyme bank" in lower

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
