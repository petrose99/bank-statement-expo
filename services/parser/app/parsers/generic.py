from __future__ import annotations

from typing import TYPE_CHECKING

if TYPE_CHECKING:
    import pdfplumber

from .base import BankParser
from ..schema import Statement


class GenericParser(BankParser):
    """Fallback parser using the shared five-column table extractor."""

    bank_id = "generic"
    display_name = "Generic"

    def detect(self, text: str) -> bool:
        return True

    def parse(self, pages: list[pdfplumber.page.Page]) -> Statement:
        full_text = "\n".join(p.extract_text() or "" for p in pages)
        meta = self.extract_metadata(full_text)
        txns = self.parse_five_column_table(pages)

        return Statement(
            bank_id=self.bank_id,
            account_holder=meta["account_holder"],
            account_number_masked=meta["account_number"],
            opening_balance=meta["opening_balance"],
            closing_balance=meta["closing_balance"],
            transactions=txns,
        )
