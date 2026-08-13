from __future__ import annotations

import csv
import io

from ..schema import Statement


def export_xero(stmt: Statement) -> bytes:
    """Xero bank statement import CSV per Xero's documented spec."""
    buf = io.StringIO()
    writer = csv.writer(buf)
    writer.writerow(["Date", "Amount", "Payee", "Description", "Reference"])
    for txn in stmt.transactions:
        writer.writerow([
            txn.date.strftime("%d/%m/%Y"),
            str(txn.amount),
            "",
            txn.description,
            "",
        ])
    return buf.getvalue().encode("utf-8")
