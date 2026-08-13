from __future__ import annotations

import re
from datetime import date, datetime
from typing import TYPE_CHECKING

if TYPE_CHECKING:
    import pdfplumber

from .base import BankParser
from ..schema import Statement


class CapitecParser(BankParser):
    """Capitec uses YYYY/MM/DD dates (unique among SA banks), five-column layout."""

    bank_id = "capitec"
    display_name = "Capitec"

    def detect(self, text: str) -> bool:
        lower = text.lower()
        return "capitec bank" in lower or "capitec" in lower

    @staticmethod
    def _parse_capitec_date(text: str) -> date | None:
        """Prefer YYYY/MM/DD, then fall back to the base date parser."""
        text = text.strip()
        m = re.match(r"\d{4}/\d{2}/\d{2}", text)
        if m:
            try:
                return datetime.strptime(m.group(), "%Y/%m/%d").date()
            except ValueError:
                pass
        return BankParser.parse_date(text)

    def parse(self, pages: list[pdfplumber.page.Page]) -> Statement:
        full_text = "\n".join(p.extract_text() or "" for p in pages)
        meta = self.extract_metadata(full_text)
        txns = self.parse_five_column_table(pages, date_parser=self._parse_capitec_date, opening_balance=meta["opening_balance"])

        return Statement(
            bank_id=self.bank_id,
            account_holder=meta["account_holder"],
            account_number_masked=meta["account_number"],
            opening_balance=meta["opening_balance"],
            closing_balance=meta["closing_balance"],
            transactions=txns,
        )
