from __future__ import annotations

import csv
import io

from ..schema import Statement


def export_quickbooks(stmt: Statement) -> bytes:
    """QuickBooks Online bank import CSV (3-column)."""
    buf = io.StringIO()
    writer = csv.writer(buf)
    writer.writerow(["Date", "Description", "Amount"])
    for txn in stmt.transactions:
        writer.writerow([
            txn.date.strftime("%m/%d/%Y"),
            txn.description,
            str(txn.amount),
        ])
    return buf.getvalue().encode("utf-8")
