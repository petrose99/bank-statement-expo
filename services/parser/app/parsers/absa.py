from __future__ import annotations

from typing import TYPE_CHECKING

if TYPE_CHECKING:
    import pdfplumber

from .base import BankParser
from ..schema import Statement


class AbsaParser(BankParser):
    """ABSA cheque statements use DD/MM/YYYY dates.
    Columns: Date | Transaction Description | Transaction Detail | Charge | Debit Amount | Credit Amount | Balance.
    Transaction detail appears on the line below the main row.
    The generic five-column parser handles the core Date/Description/Debit/Credit/Balance;
    ABSA's extra Charge and split Description/Detail columns are merged by multi-line handling.
    """

    bank_id = "absa"
    display_name = "ABSA"

    def detect(self, text: str) -> bool:
        lower = text.lower()
        return "absa bank" in lower or "absa group" in lower or "absa" in lower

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
