from __future__ import annotations

import csv
import io

from ..schema import Statement


def export_csv(stmt: Statement) -> bytes:
    buf = io.StringIO()
    writer = csv.writer(buf)
    writer.writerow(["Date", "Description", "Debit", "Credit", "Balance"])
    for txn in stmt.transactions:
        writer.writerow([
            txn.date.isoformat(),
            txn.description,
            str(txn.debit) if txn.debit else "",
            str(txn.credit) if txn.credit else "",
            str(txn.balance) if txn.balance else "",
        ])
    return buf.getvalue().encode("utf-8")
