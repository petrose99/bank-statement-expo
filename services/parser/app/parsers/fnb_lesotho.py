from __future__ import annotations

from .fnb import FNBParser


class FNBLesothoParser(FNBParser):
    """FNB Lesotho uses the FirstRand group statement template: DD Mon dates,
    bare amounts are debits, 'Cr' suffix marks credits. Layout inherited from
    FNBParser; not yet verified against a real Lesotho statement."""

    bank_id = "fnb_lesotho"
    country = "LS"
    display_name = "FNB Lesotho"

    def detect(self, text: str) -> bool:
        lower = text.lower()
        return "fnb lesotho" in lower or "first national bank lesotho" in lower
