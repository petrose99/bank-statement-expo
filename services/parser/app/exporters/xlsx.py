from __future__ import annotations

import io
from openpyxl import Workbook
from openpyxl.styles import Font, numbers

from ..schema import Statement


def export_xlsx(stmt: Statement) -> bytes:
    wb = Workbook()
    ws = wb.active
    ws.title = "Statement"

    bold = Font(bold=True)
    ws.append(["Bank", stmt.bank_id.upper()])
    ws.append(["Account Holder", stmt.account_holder])
    ws.append(["Account Number", stmt.account_number_masked])
    ws.append(["Currency", stmt.currency])
    ws.append(["Period", str(stmt.period_start or ""), str(stmt.period_end or "")])
    ws.append(["Opening Balance", float(stmt.opening_balance) if stmt.opening_balance else ""])
    ws.append(["Closing Balance", float(stmt.closing_balance) if stmt.closing_balance else ""])
    ws.append(["Reconciled", "Yes" if stmt.reconciled else "No"])
    ws.append([])

    headers = ["Date", "Description", "Debit", "Credit", "Amount", "Balance"]
    ws.append(headers)
    for cell in ws[ws.max_row]:
        cell.font = bold

    zar_fmt = '#,##0.00'
    for txn in stmt.transactions:
        row = ws.max_row + 1
        ws.append([
            txn.date.isoformat(),
            txn.description,
            float(txn.debit) if txn.debit else "",
            float(txn.credit) if txn.credit else "",
            float(txn.amount),
            float(txn.balance) if txn.balance else "",
        ])
        for col in [3, 4, 5, 6]:
            cell = ws.cell(row=row, column=col)
            if cell.value != "":
                cell.number_format = zar_fmt

    for col in ws.columns:
        max_len = max((len(str(c.value or "")) for c in col), default=10)
        ws.column_dimensions[col[0].column_letter].width = min(max_len + 2, 40)

    buf = io.BytesIO()
    wb.save(buf)
    return buf.getvalue()
