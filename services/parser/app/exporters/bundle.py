from __future__ import annotations

import io
import zipfile

from ..schema import Statement
from .xlsx import export_xlsx
from .csv_generic import export_csv
from .sage import export_sage
from .xero import export_xero
from .quickbooks import export_quickbooks

EXPORTERS = {
    "xlsx": ("statement.xlsx", export_xlsx),
    "csv": ("statement.csv", export_csv),
    "sage": ("statement_sage.csv", export_sage),
    "xero": ("statement_xero.csv", export_xero),
    "quickbooks": ("statement_quickbooks.csv", export_quickbooks),
}


def export_bundle(stmt: Statement, formats: list[str] | None = None) -> bytes:
    if formats is None:
        formats = list(EXPORTERS.keys())

    buf = io.BytesIO()
    with zipfile.ZipFile(buf, "w", zipfile.ZIP_DEFLATED) as zf:
        for fmt in formats:
            if fmt not in EXPORTERS:
                continue
            filename, exporter = EXPORTERS[fmt]
            zf.writestr(filename, exporter(stmt))

    return buf.getvalue()
