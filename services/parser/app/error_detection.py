from __future__ import annotations

from datetime import timedelta

from .confidence import DocumentConfidence
from .schema import FieldWarning, Statement


def detect_errors(
    stmt: Statement, confidence: DocumentConfidence
) -> list[FieldWarning]:
    warnings: list[FieldWarning] = []

    if not stmt.account_holder or stmt.account_holder == "Unknown":
        warnings.append(FieldWarning(
            field="account_holder",
            issue="Account holder name is missing or could not be read",
            severity="error",
            raw_value=stmt.account_holder,
        ))

    if not stmt.account_number_masked or stmt.account_number_masked == "":
        warnings.append(FieldWarning(
            field="account_number",
            issue="Account number is missing",
            severity="error",
            raw_value=None,
        ))

    if stmt.opening_balance is None:
        warnings.append(FieldWarning(
            field="opening_balance",
            issue="Opening balance could not be extracted",
            severity="warning",
            raw_value=None,
        ))

    if stmt.closing_balance is None:
        warnings.append(FieldWarning(
            field="closing_balance",
            issue="Closing balance could not be extracted",
            severity="warning",
            raw_value=None,
        ))

    if not stmt.transactions:
        warnings.append(FieldWarning(
            field="transactions",
            issue="No transactions could be extracted from the document",
            severity="error",
            raw_value=None,
        ))

    if stmt.period_start and stmt.period_end:
        margin = timedelta(days=7)
        for i, txn in enumerate(stmt.transactions):
            if txn.date < stmt.period_start - margin or txn.date > stmt.period_end + margin:
                warnings.append(FieldWarning(
                    field=f"transactions[{i}].date",
                    issue=f"Transaction date {txn.date} is outside the statement period "
                          f"({stmt.period_start} to {stmt.period_end})",
                    severity="warning",
                    raw_value=str(txn.date),
                ))

    for i, txn in enumerate(stmt.transactions):
        if txn.date.month <= 12 and txn.date.day <= 12 and txn.date.month != txn.date.day:
            warnings.append(FieldWarning(
                field=f"transactions[{i}].date",
                issue=f"Date {txn.date} is ambiguous — could be DD/MM or MM/DD",
                severity="info",
                raw_value=str(txn.date),
            ))

    if (
        stmt.opening_balance is not None
        and stmt.closing_balance is not None
        and stmt.transactions
        and not stmt.reconciled
    ):
        running = stmt.opening_balance
        for txn in stmt.transactions:
            running += txn.amount
        diff = abs(running - stmt.closing_balance)
        if diff > 0:
            warnings.append(FieldWarning(
                field="closing_balance",
                issue=f"Running balance mismatch: computed {running}, expected {stmt.closing_balance} (diff {diff})",
                severity="warning",
                raw_value=str(stmt.closing_balance),
            ))

    for name, fc in confidence.fields.items():
        if fc.confidence < 0.6 and fc.value:
            warnings.append(FieldWarning(
                field=name,
                issue=f"Low confidence extraction ({fc.confidence:.0%}) — may be incorrect",
                severity="warning",
                raw_value=fc.value,
            ))

    return warnings
