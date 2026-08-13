from __future__ import annotations

from .base import BankParser
from .generic import GenericParser
from .fnb import FNBParser
from .standard_bank import StandardBankParser
from .absa import AbsaParser
from .nedbank import NedbankParser
from .capitec import CapitecParser
from .investec import InvestecParser
from .discovery import DiscoveryParser
from .tymebank import TymeBankParser
from .african_bank import AfricanBankParser
from .standard_lesotho import StandardLesothoParser
from .nedbank_lesotho import NedbankLesothoParser
from .fnb_lesotho import FNBLesothoParser
from .lesotho_post_bank import LesothoPostBankParser


PARSERS: list[BankParser] = [
    # South Africa
    FNBParser(),
    StandardBankParser(),
    AbsaParser(),
    NedbankParser(),
    CapitecParser(),
    InvestecParser(),
    DiscoveryParser(),
    TymeBankParser(),
    AfricanBankParser(),
    # Lesotho
    StandardLesothoParser(),
    NedbankLesothoParser(),
    FNBLesothoParser(),
    LesothoPostBankParser(),
    GenericParser(),  # always last
]


def get_parser(bank_id: str) -> BankParser:
    for p in PARSERS:
        if p.bank_id == bank_id:
            return p
    return PARSERS[-1]
