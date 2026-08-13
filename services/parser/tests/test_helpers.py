from decimal import Decimal
from datetime import date
from app.parsers.base import BankParser
from app.detectors import detect_currency


def test_parse_date_dd_mm_yyyy():
    assert BankParser.parse_date("15/03/2024") == date(2024, 3, 15)


def test_parse_date_dd_mmm_yyyy():
    assert BankParser.parse_date("15 Mar 2024") == date(2024, 3, 15)


def test_parse_amount_simple():
    assert BankParser.parse_amount("1,234.56") == Decimal("1234.56")


def test_parse_amount_debit():
    assert BankParser.parse_amount("500.00Dr") == Decimal("-500.00")


def test_parse_amount_credit():
    assert BankParser.parse_amount("500.00Cr") == Decimal("500.00")


def test_parse_amount_rand_prefix():
    assert BankParser.parse_amount("R1,000.00") == Decimal("1000.00")


def test_parse_amount_parens():
    assert BankParser.parse_amount("(250.00)") == Decimal("-250.00")


def test_parse_amount_loti_prefix():
    assert BankParser.parse_amount("M1,234.56") == Decimal("1234.56")
    assert BankParser.parse_amount("M 1,234.56") == Decimal("1234.56")
    assert BankParser.parse_amount("LSL 1,234.56") == Decimal("1234.56")
    assert BankParser.parse_amount("ZAR 100.00") == Decimal("100.00")
    assert BankParser.parse_amount("(M100.00)") == Decimal("-100.00")


def test_detect_currency_zar():
    text = "Opening Balance: R 15,230.45\nClosing Balance: R 37,133.53"
    assert detect_currency(text) == "ZAR"


def test_detect_currency_lsl():
    text = "Opening Balance: M 15,230.45\nClosing Balance: M 37,133.53"
    assert detect_currency(text) == "LSL"
