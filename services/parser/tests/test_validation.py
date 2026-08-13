from decimal import Decimal
from datetime import date
from app.schema import Statement, Transaction
from app.validation import reconcile


def test_reconcile_success():
    stmt = Statement(
        bank_id="test",
        account_holder="Test",
        account_number_masked="****1234",
        opening_balance=Decimal("1000.00"),
        closing_balance=Decimal("1250.00"),
        transactions=[
            Transaction(date=date(2024, 1, 1), description="Deposit", amount=Decimal("500.00"), balance=Decimal("1500.00")),
            Transaction(date=date(2024, 1, 2), description="Payment", amount=Decimal("-250.00"), balance=Decimal("1250.00")),
        ],
    )
    result = reconcile(stmt)
    assert result.reconciled is True
    assert len(result.reconciliation_warnings) == 0


def test_reconcile_mismatch():
    stmt = Statement(
        bank_id="test",
        account_holder="Test",
        account_number_masked="****1234",
        opening_balance=Decimal("1000.00"),
        closing_balance=Decimal("9999.00"),
        transactions=[
            Transaction(date=date(2024, 1, 1), description="Deposit", amount=Decimal("500.00")),
        ],
    )
    result = reconcile(stmt)
    assert result.reconciled is False
    assert any("mismatch" in w.lower() for w in result.reconciliation_warnings)
