from __future__ import annotations

import csv
import io

from ..schema import Statement


def export_sage(stmt: Statement) -> bytes:
    """Sage Accounting / Pastel bank-import CSV."""
    buf = io.StringIO()
    writer = csv.writer(buf)
    writer.writerow(["Date", "Reference", "Description", "Amount"])
    for txn in stmt.transactions:
        writer.writerow([
            txn.date.strftime("%d/%m/%Y"),
            "",
            txn.description,
            str(txn.amount),
        ])
    return buf.getvalue().encode("utf-8")
