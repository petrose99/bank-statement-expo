from decimal import Decimal
from .schema import Statement


def reconcile(stmt: Statement) -> Statement:
    """Running-balance check: opening + sum(amounts) ≈ closing."""
    if stmt.opening_balance is None or stmt.closing_balance is None:
        stmt.reconciliation_warnings.append(
            "Missing opening or closing balance — cannot reconcile"
        )
        return stmt

    running = stmt.opening_balance
    tolerance = Decimal("0.02")

    for i, txn in enumerate(stmt.transactions):
        running += txn.amount
        if txn.balance is not None and abs(running - txn.balance) > tolerance:
            stmt.reconciliation_warnings.append(
                f"Row {i + 1}: expected balance {running}, got {txn.balance}"
            )

    if abs(running - stmt.closing_balance) <= tolerance:
        stmt.reconciled = True
    else:
        stmt.reconciliation_warnings.append(
            f"Final balance mismatch: computed {running}, statement says {stmt.closing_balance}"
        )

    return stmt
