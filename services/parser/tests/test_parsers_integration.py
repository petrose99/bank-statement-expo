"""Integration tests: run each synthetic PDF through detection + parsing."""

from __future__ import annotations

import os
from decimal import Decimal

import pdfplumber
import pytest

from app.detectors import detect_bank
from app.parsers.registry import PARSERS

FIXTURES = os.path.join(os.path.dirname(__file__), "fixtures")


def _load(filename: str):
    path = os.path.join(FIXTURES, filename)
    pdf = pdfplumber.open(path)
    pages = pdf.pages
    text = "\n".join(p.extract_text() or "" for p in pages)
    return pages, text, pdf


BANK_FILES = [
    ("fnb", "fnb_statement.pdf"),
    ("standard_bank", "standard_bank_statement.pdf"),
    ("nedbank", "nedbank_statement.pdf"),
    ("capitec", "capitec_statement.pdf"),
    ("discovery", "discovery_statement.pdf"),
    ("tymebank", "tymebank_statement.pdf"),
    ("african_bank", "african_bank_statement.pdf"),
    ("absa", "absa_statement.pdf"),
    ("investec", "investec_statement.pdf"),
    ("standard_lesotho", "standard_lesotho_statement.pdf"),
    ("nedbank_lesotho", "nedbank_lesotho_statement.pdf"),
    ("fnb_lesotho", "fnb_lesotho_statement.pdf"),
    ("lesotho_post_bank", "lesotho_post_bank_statement.pdf"),
]


@pytest.mark.parametrize("expected_bank,filename", BANK_FILES)
def test_bank_detection(expected_bank, filename):
    _, text, pdf = _load(filename)
    result = detect_bank(text)
    pdf.close()
    assert result is not None, f"Failed to detect bank for {filename}"
    assert result.bank_id == expected_bank, (
        f"Expected {expected_bank}, got {result.bank_id} for {filename}"
    )


@pytest.mark.parametrize("expected_bank,filename", BANK_FILES)
def test_parser_returns_transactions(expected_bank, filename):
    pages, text, pdf = _load(filename)
    parser = None
    for p in PARSERS:
        if p.bank_id == expected_bank:
            parser = p
            break
    assert parser is not None, f"No parser for {expected_bank}"
    stmt = parser.parse(pages)
    pdf.close()
    assert stmt.bank_id == expected_bank
    assert len(stmt.transactions) > 0, f"No transactions parsed from {filename}"


def test_fnb_amounts():
    pages, _, pdf = _load("fnb_statement.pdf")
    from app.parsers.fnb import FNBParser
    stmt = FNBParser().parse(pages)
    pdf.close()
    debits = [t for t in stmt.transactions if t.amount < 0]
    credits = [t for t in stmt.transactions if t.amount > 0]
    assert len(debits) > 0, "FNB should have debit transactions"
    assert len(credits) > 0, "FNB should have credit transactions"
    salary = next((t for t in stmt.transactions if "SALARY" in t.description), None)
    assert salary is not None, "Should find salary transaction"
    assert salary.amount > 0, "Salary should be a credit (positive)"


def test_five_col_parser_amounts():
    pages, _, pdf = _load("standard_bank_statement.pdf")
    from app.parsers.standard_bank import StandardBankParser
    stmt = StandardBankParser().parse(pages)
    pdf.close()
    assert len(stmt.transactions) >= 10
    shoprite = next((t for t in stmt.transactions if "SHOPRITE" in t.description), None)
    assert shoprite is not None
    assert shoprite.amount < 0, "Shoprite purchase should be debit"
    salary = next((t for t in stmt.transactions if "SALARY" in t.description), None)
    assert salary is not None
    assert salary.amount > 0, "Salary should be credit"


def test_capitec_date_format():
    pages, _, pdf = _load("capitec_statement.pdf")
    from app.parsers.capitec import CapitecParser
    stmt = CapitecParser().parse(pages)
    pdf.close()
    assert len(stmt.transactions) > 0
    assert stmt.transactions[0].date.year == 2024
    assert stmt.transactions[0].date.month == 7


def test_metadata_extraction():
    pages, _, pdf = _load("standard_bank_statement.pdf")
    from app.parsers.standard_bank import StandardBankParser
    stmt = StandardBankParser().parse(pages)
    pdf.close()
    assert stmt.account_holder != "Unknown"
    assert stmt.opening_balance is not None
    assert stmt.closing_balance is not None


LESOTHO_MISDETECTION = [
    ("standard_lesotho_statement.pdf", "standard_lesotho", ["standard_bank"]),
    ("nedbank_lesotho_statement.pdf", "nedbank_lesotho", ["nedbank"]),
    ("fnb_lesotho_statement.pdf", "fnb_lesotho", ["fnb"]),
    ("lesotho_post_bank_statement.pdf", "lesotho_post_bank", []),
]


@pytest.mark.parametrize("filename,expected,forbidden", LESOTHO_MISDETECTION)
def test_lesotho_not_detected_as_sa_parent(filename, expected, forbidden):
    _, text, pdf = _load(filename)
    result = detect_bank(text)
    pdf.close()
    assert result.bank_id == expected, (
        f"Expected {expected}, got {result.bank_id} for {filename}"
    )
    assert result.bank_id not in forbidden, (
        f"{filename} misdetected as SA parent: {result.bank_id}"
    )


LESOTHO_CURRENCY_FILES = [
    ("standard_lesotho_statement.pdf", "LSL"),
    ("nedbank_lesotho_statement.pdf", "LSL"),
    ("lesotho_post_bank_statement.pdf", "LSL"),
    ("standard_bank_statement.pdf", "ZAR"),
    ("nedbank_statement.pdf", "ZAR"),
]


@pytest.mark.parametrize("filename,expected_currency", LESOTHO_CURRENCY_FILES)
def test_currency_detection(filename, expected_currency):
    from app.detectors import detect_currency
    _, text, pdf = _load(filename)
    pdf.close()
    assert detect_currency(text) == expected_currency


LESOTHO_AMOUNT_FILES = [
    "standard_lesotho_statement.pdf",
    "nedbank_lesotho_statement.pdf",
    "lesotho_post_bank_statement.pdf",
    "fnb_lesotho_statement.pdf",
]


@pytest.mark.parametrize("filename", LESOTHO_AMOUNT_FILES)
def test_lesotho_amounts_parsed(filename):
    pages, text, pdf = _load(filename)
    result = detect_bank(text)
    parser = None
    for p in PARSERS:
        if p.bank_id == result.bank_id:
            parser = p
            break
    assert parser is not None
    stmt = parser.parse(pages)
    pdf.close()
    assert len(stmt.transactions) > 0, f"No transactions parsed from {filename}"
    for txn in stmt.transactions:
        assert txn.amount is not None, f"Transaction has None amount in {filename}: {txn.description}"
