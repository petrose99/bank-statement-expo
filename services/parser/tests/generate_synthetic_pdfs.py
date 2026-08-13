"""Generate synthetic bank statement PDFs for all 9 SA banks.

Each PDF matches the confirmed format for its bank so the parsers can be
calibrated and tested against known expected output.

Usage:
    pip install fpdf2
    python -m tests.generate_synthetic_pdfs
"""

from __future__ import annotations

import os
from fpdf import FPDF

OUTPUT_DIR = os.path.join(os.path.dirname(__file__), "fixtures")

TRANSACTIONS_5COL = [
    # (date_str, description, debit, credit, balance)
    ("{date_prefix}01/07/2024", "Opening Balance", "", "", "15,230.45"),
    ("{date_prefix}02/07/2024", "SHOPRITE GREENACRES PE", "1,245.89", "", "13,984.56"),
    ("{date_prefix}03/07/2024", "SALARY DEPOSIT ABC COMPANY", "", "28,500.00", "42,484.56"),
    ("{date_prefix}05/07/2024", "WOOLWORTHS CARD PURCHASE", "876.30", "", "41,608.26"),
    ("{date_prefix}08/07/2024", "DEBIT ORDER INSURANCE CO", "1,350.00", "", "40,258.26"),
    ("{date_prefix}10/07/2024", "ATM WITHDRAWAL MALL OF AFRICA", "2,000.00", "", "38,258.26"),
    ("{date_prefix}12/07/2024", "TRANSFER FROM J SMITH", "", "5,000.00", "43,258.26"),
    ("{date_prefix}15/07/2024", "MUNICIPAL RATES PAYMENT", "3,456.78", "", "39,801.48"),
    ("{date_prefix}18/07/2024", "CHECKERS HYPER BRACKENFELL", "567.90", "", "39,233.58"),
    ("{date_prefix}20/07/2024", "INTEREST CREDIT", "", "123.45", "39,357.03"),
    ("{date_prefix}22/07/2024", "ENGEN FUEL N1 CITY", "980.00", "", "38,377.03"),
    ("{date_prefix}25/07/2024", "VODACOM AIRTIME PURCHASE", "299.00", "", "38,078.03"),
    ("{date_prefix}28/07/2024", "DSTV SUBSCRIPTION", "869.00", "", "37,209.03"),
    ("{date_prefix}30/07/2024", "BANK CHARGES", "75.50", "", "37,133.53"),
    ("{date_prefix}31/07/2024", "CLOSING BALANCE", "", "", "37,133.53"),
]

FNB_TRANSACTIONS = [
    # (day, month_abbr, description, amount, balance, fee)
    ("01", "Jul", "Opening Balance", "", "15,230.45", ""),
    ("02", "Jul", "SHOPRITE GREENACRES PE", "1,245.89", "13,984.56", ""),
    ("03", "Jul", "SALARY DEPOSIT ABC COMPANY", "28,500.00Cr", "42,484.56", ""),
    ("05", "Jul", "WOOLWORTHS CARD PURCHASE", "876.30", "41,608.26", ""),
    ("08", "Jul", "DEBIT ORDER INSURANCE CO", "1,350.00", "40,258.26", "3.50"),
    ("10", "Jul", "ATM WITHDRAWAL MALL OF AFRICA", "2,000.00", "38,258.26", "8.00"),
    ("12", "Jul", "TRANSFER FROM J SMITH", "5,000.00Cr", "43,258.26", ""),
    ("15", "Jul", "MUNICIPAL RATES PAYMENT", "3,456.78", "39,801.48", "3.50"),
    ("18", "Jul", "CHECKERS HYPER BRACKENFELL", "567.90", "39,233.58", ""),
    ("20", "Jul", "INTEREST CREDIT", "123.45Cr", "39,357.03", ""),
    ("22", "Jul", "ENGEN FUEL N1 CITY", "980.00", "38,377.03", ""),
    ("25", "Jul", "VODACOM AIRTIME PURCHASE", "299.00", "38,078.03", ""),
    ("28", "Jul", "DSTV SUBSCRIPTION", "869.00", "37,209.03", "3.50"),
    ("30", "Jul", "BANK CHARGES", "75.50", "37,133.53", ""),
]


def _make_pdf() -> FPDF:
    pdf = FPDF()
    pdf.set_auto_page_break(auto=True, margin=15)
    pdf.add_page()
    pdf.set_font("Helvetica", size=10)
    return pdf


def _header_line(pdf: FPDF, label: str, value: str):
    pdf.set_font("Helvetica", "B", 10)
    pdf.cell(50, 6, label, new_x="RIGHT")
    pdf.set_font("Helvetica", "", 10)
    pdf.cell(0, 6, value, new_x="LMARGIN", new_y="NEXT")


def _standard_metadata(pdf: FPDF, bank_name: str, currency_prefix: str = "R",
                       holder: str = "Mr Thabo Mokoena"):
    pdf.set_font("Helvetica", "B", 14)
    pdf.cell(0, 10, f"{bank_name}", new_x="LMARGIN", new_y="NEXT")
    pdf.set_font("Helvetica", "", 10)
    pdf.ln(4)
    _header_line(pdf, "Account Name:", holder)
    _header_line(pdf, "Account Number:", "1234567890")
    _header_line(pdf, "Statement Period:", "01 July 2024 - 31 July 2024")
    _header_line(pdf, "Opening Balance:", f"{currency_prefix} 15,230.45")
    _header_line(pdf, "Closing Balance:", f"{currency_prefix} 37,133.53")
    pdf.ln(6)


def _five_col_header(pdf: FPDF):
    pdf.set_font("Helvetica", "B", 9)
    pdf.cell(25, 6, "Date")
    pdf.cell(75, 6, "Description")
    pdf.cell(25, 6, "Debit", align="R")
    pdf.cell(25, 6, "Credit", align="R")
    pdf.cell(30, 6, "Balance", align="R")
    pdf.ln()
    pdf.line(10, pdf.get_y(), 200, pdf.get_y())
    pdf.ln(2)
    pdf.set_font("Helvetica", "", 9)


def _format_date_dd_mm_yyyy(raw: str) -> str:
    return raw.replace("{date_prefix}", "")


def _format_date_yyyy_mm_dd(raw: str) -> str:
    d = raw.replace("{date_prefix}", "")
    parts = d.split("/")
    return f"{parts[2]}/{parts[1]}/{parts[0]}"


def generate_standard_five_col(bank_name: str, filename: str, date_formatter=None,
                               currency_prefix: str = "R",
                               holder: str = "Mr Thabo Mokoena"):
    fmt = date_formatter or _format_date_dd_mm_yyyy
    pdf = _make_pdf()
    _standard_metadata(pdf, bank_name, currency_prefix=currency_prefix, holder=holder)
    _five_col_header(pdf)
    for row in TRANSACTIONS_5COL:
        d, desc, debit, credit, bal = row
        pdf.cell(25, 5, fmt(d))
        pdf.cell(75, 5, desc)
        pdf.cell(25, 5, debit, align="R")
        pdf.cell(25, 5, credit, align="R")
        pdf.cell(30, 5, bal, align="R")
        pdf.ln()
    path = os.path.join(OUTPUT_DIR, filename)
    pdf.output(path)
    print(f"  Generated {path}")


def generate_fnb():
    pdf = _make_pdf()
    pdf.set_font("Helvetica", "B", 14)
    pdf.cell(0, 10, "First National Bank (FNB)", new_x="LMARGIN", new_y="NEXT")
    pdf.set_font("Helvetica", "", 10)
    pdf.ln(4)
    _header_line(pdf, "Account Holder:", "Mr Thabo Mokoena")
    _header_line(pdf, "Account Number:", "62012345678")
    _header_line(pdf, "Statement Period:", "01 July 2024 - 31 July 2024")
    _header_line(pdf, "Opening Balance:", "15,230.45")
    _header_line(pdf, "Closing Balance:", "37,133.53")
    pdf.ln(6)

    pdf.set_font("Helvetica", "B", 9)
    pdf.cell(15, 6, "Date")
    pdf.cell(75, 6, "Description")
    pdf.cell(30, 6, "Amount", align="R")
    pdf.cell(30, 6, "Balance", align="R")
    pdf.cell(30, 6, "Accrued Charges", align="R")
    pdf.ln()
    pdf.line(10, pdf.get_y(), 200, pdf.get_y())
    pdf.ln(2)
    pdf.set_font("Helvetica", "", 9)

    for row in FNB_TRANSACTIONS:
        day, month, desc, amt, bal, fee = row
        pdf.cell(15, 5, f"{day} {month}")
        pdf.cell(75, 5, desc)
        pdf.cell(30, 5, amt, align="R")
        pdf.cell(30, 5, bal, align="R")
        pdf.cell(30, 5, fee, align="R")
        pdf.ln()

    path = os.path.join(OUTPUT_DIR, "fnb_statement.pdf")
    pdf.output(path)
    print(f"  Generated {path}")


def generate_absa():
    pdf = _make_pdf()
    pdf.set_font("Helvetica", "B", 14)
    pdf.cell(0, 10, "Absa Bank", new_x="LMARGIN", new_y="NEXT")
    pdf.set_font("Helvetica", "", 10)
    pdf.ln(4)
    _standard_metadata(pdf, "Absa Group Limited")
    pdf.set_font("Helvetica", "B", 8)
    pdf.cell(22, 6, "Date")
    pdf.cell(45, 6, "Description")
    pdf.cell(35, 6, "Detail")
    pdf.cell(18, 6, "Charge", align="R")
    pdf.cell(22, 6, "Debit", align="R")
    pdf.cell(22, 6, "Credit", align="R")
    pdf.cell(25, 6, "Balance", align="R")
    pdf.ln()
    pdf.line(10, pdf.get_y(), 200, pdf.get_y())
    pdf.ln(2)
    pdf.set_font("Helvetica", "", 8)

    rows = [
        ("02/07/2024", "CARD PURCHASE", "SHOPRITE PE", "3.50", "1,245.89", "", "13,984.56"),
        ("03/07/2024", "ACB CREDIT", "SALARY ABC CO", "", "", "28,500.00", "42,484.56"),
        ("05/07/2024", "CARD PURCHASE", "WOOLWORTHS JHB", "3.50", "876.30", "", "41,608.26"),
        ("08/07/2024", "DEBIT ORDER", "INSURANCE CO", "3.50", "1,350.00", "", "40,258.26"),
        ("10/07/2024", "ATM CASH", "MALL OF AFRICA", "8.00", "2,000.00", "", "38,258.26"),
        ("12/07/2024", "ACB CREDIT", "J SMITH TRF", "", "", "5,000.00", "43,258.26"),
        ("15/07/2024", "PAYMENT", "MUNI RATES", "3.50", "3,456.78", "", "39,801.48"),
    ]

    for row in rows:
        d, desc, detail, charge, debit, credit, bal = row
        pdf.cell(22, 5, d)
        pdf.cell(45, 5, desc)
        pdf.cell(35, 5, detail)
        pdf.cell(18, 5, charge, align="R")
        pdf.cell(22, 5, debit, align="R")
        pdf.cell(22, 5, credit, align="R")
        pdf.cell(25, 5, bal, align="R")
        pdf.ln()

    path = os.path.join(OUTPUT_DIR, "absa_statement.pdf")
    pdf.output(path)
    print(f"  Generated {path}")


def generate_investec():
    pdf = _make_pdf()
    _standard_metadata(pdf, "Investec Private Bank")
    pdf.set_font("Helvetica", "B", 9)
    pdf.cell(25, 6, "Posting Date")
    pdf.cell(25, 6, "Value Date")
    pdf.cell(55, 6, "Description")
    pdf.cell(25, 6, "Debit", align="R")
    pdf.cell(25, 6, "Credit", align="R")
    pdf.cell(25, 6, "Balance", align="R")
    pdf.ln()
    pdf.line(10, pdf.get_y(), 200, pdf.get_y())
    pdf.ln(2)
    pdf.set_font("Helvetica", "", 9)

    rows = [
        ("02/07/2024", "02/07/2024", "SHOPRITE GREENACRES", "1,245.89", "", "13,984.56"),
        ("03/07/2024", "03/07/2024", "SALARY ABC COMPANY", "", "28,500.00", "42,484.56"),
        ("05/07/2024", "05/07/2024", "WOOLWORTHS PURCHASE", "876.30", "", "41,608.26"),
        ("08/07/2024", "08/07/2024", "INSURANCE DEBIT ORDER", "1,350.00", "", "40,258.26"),
        ("10/07/2024", "11/07/2024", "ATM WITHDRAWAL", "2,000.00", "", "38,258.26"),
        ("12/07/2024", "12/07/2024", "TRANSFER J SMITH", "", "5,000.00", "43,258.26"),
    ]
    for row in rows:
        pd, vd, desc, debit, credit, bal = row
        pdf.cell(25, 5, pd)
        pdf.cell(25, 5, vd)
        pdf.cell(55, 5, desc)
        pdf.cell(25, 5, debit, align="R")
        pdf.cell(25, 5, credit, align="R")
        pdf.cell(25, 5, bal, align="R")
        pdf.ln()

    path = os.path.join(OUTPUT_DIR, "investec_statement.pdf")
    pdf.output(path)
    print(f"  Generated {path}")


def generate_fnb_lesotho(holder: str = "Mr Teboho Letsie"):
    pdf = _make_pdf()
    pdf.set_font("Helvetica", "B", 14)
    pdf.cell(0, 10, "First National Bank Lesotho (FNB Lesotho)", new_x="LMARGIN", new_y="NEXT")
    pdf.set_font("Helvetica", "", 10)
    pdf.ln(4)
    _header_line(pdf, "Account Holder:", holder)
    _header_line(pdf, "Account Number:", "62012345678")
    _header_line(pdf, "Statement Period:", "01 July 2024 - 31 July 2024")
    _header_line(pdf, "Opening Balance:", "15,230.45")
    _header_line(pdf, "Closing Balance:", "37,133.53")
    pdf.ln(6)

    pdf.set_font("Helvetica", "B", 9)
    pdf.cell(15, 6, "Date")
    pdf.cell(75, 6, "Description")
    pdf.cell(30, 6, "Amount", align="R")
    pdf.cell(30, 6, "Balance", align="R")
    pdf.cell(30, 6, "Accrued Charges", align="R")
    pdf.ln()
    pdf.line(10, pdf.get_y(), 200, pdf.get_y())
    pdf.ln(2)
    pdf.set_font("Helvetica", "", 9)

    for row in FNB_TRANSACTIONS:
        day, month, desc, amt, bal, fee = row
        pdf.cell(15, 5, f"{day} {month}")
        pdf.cell(75, 5, desc)
        pdf.cell(30, 5, amt, align="R")
        pdf.cell(30, 5, bal, align="R")
        pdf.cell(30, 5, fee, align="R")
        pdf.ln()

    path = os.path.join(OUTPUT_DIR, "fnb_lesotho_statement.pdf")
    pdf.output(path)
    print(f"  Generated {path}")


def main():
    os.makedirs(OUTPUT_DIR, exist_ok=True)
    print("Generating synthetic bank statement PDFs...")

    generate_fnb()

    generate_standard_five_col("Standard Bank", "standard_bank_statement.pdf")
    generate_standard_five_col("Nedbank", "nedbank_statement.pdf")
    generate_standard_five_col("Capitec Bank", "capitec_statement.pdf", _format_date_yyyy_mm_dd)
    generate_standard_five_col("Discovery Bank", "discovery_statement.pdf")
    generate_standard_five_col("TymeBank Personal Bank Statement", "tymebank_statement.pdf")
    generate_standard_five_col("African Bank", "african_bank_statement.pdf")

    generate_absa()
    generate_investec()

    # Lesotho banks
    ls_holder = "Mr Teboho Letsie"
    generate_standard_five_col("Standard Lesotho Bank", "standard_lesotho_statement.pdf",
                               currency_prefix="M", holder=ls_holder)
    generate_standard_five_col("Nedbank Lesotho", "nedbank_lesotho_statement.pdf",
                               currency_prefix="M", holder=ls_holder)
    generate_standard_five_col("Lesotho Post Bank", "lesotho_post_bank_statement.pdf",
                               currency_prefix="M", holder=ls_holder)
    generate_fnb_lesotho(ls_holder)

    print(f"\nAll PDFs written to {OUTPUT_DIR}/")


if __name__ == "__main__":
    main()
