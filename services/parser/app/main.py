from __future__ import annotations

import json
import os
import tempfile
from base64 import b64encode
from dataclasses import asdict
from datetime import date
from decimal import Decimal
from pathlib import Path

from fastapi import FastAPI, File, Form, Header, HTTPException, Query, UploadFile
from fastapi.responses import JSONResponse, Response

from .pipeline import detect, parse, parse_with_review, ParseError, ParseResult
from .exporters.bundle import export_bundle
from .parsers.registry import PARSERS
from .schema import Statement, Transaction

app = FastAPI(title="Klaar Parser Service")

API_KEY = os.getenv("API_KEY", "dev-api-key-change-in-prod")
UPLOAD_DIR = Path(os.getenv("UPLOAD_DIR", tempfile.gettempdir()))
MAX_FILE_SIZE = 20 * 1024 * 1024

ALLOWED_CONTENT_TYPES = {
    "application/pdf",
    "image/jpeg",
    "image/png",
}


def _check_api_key(x_api_key: str | None):
    if x_api_key != API_KEY:
        raise HTTPException(status_code=401, detail="Invalid API key")


def _serialize_statement(stmt: Statement) -> dict:
    stmt_dict = asdict(stmt)
    for txn in stmt_dict["transactions"]:
        for k, v in txn.items():
            if isinstance(v, date):
                txn[k] = v.isoformat()
            elif isinstance(v, Decimal):
                txn[k] = str(v)
    for k in ["opening_balance", "closing_balance"]:
        if stmt_dict[k] is not None:
            stmt_dict[k] = str(stmt_dict[k])
    for k in ["period_start", "period_end"]:
        if stmt_dict[k] is not None:
            stmt_dict[k] = stmt_dict[k].isoformat() if hasattr(stmt_dict[k], "isoformat") else str(stmt_dict[k])
    return stmt_dict


def _serialize_parse_result(result: ParseResult) -> dict:
    stmt_dict = _serialize_statement(result.statement)
    confidence_dict = {
        "overall": result.confidence.overall,
        "extraction_method": result.confidence.extraction_method,
        "fields": {
            name: {
                "field_name": fc.field_name,
                "value": fc.value,
                "confidence": fc.confidence,
                "source": fc.source,
            }
            for name, fc in result.confidence.fields.items()
        },
    }
    warnings_list = [
        {
            "field": w.field,
            "issue": w.issue,
            "severity": w.severity,
            "raw_value": w.raw_value,
        }
        for w in result.warnings
    ]
    return {
        "statement": stmt_dict,
        "confidence": confidence_dict,
        "warnings": warnings_list,
        "extraction_method": result.extraction_method,
        "needs_review": result.needs_review,
    }


@app.get("/health")
def health():
    return {"status": "ok"}


@app.get("/banks")
def list_banks():
    """Supported banks grouped by country."""
    return {"banks": [
        {"bank_id": p.bank_id, "country": p.country, "display_name": p.display_name}
        for p in PARSERS if p.bank_id != "generic"
    ]}


@app.post("/detect")
async def detect_endpoint(
    file: UploadFile = File(...),
    password: str = Form(None),
    x_api_key: str | None = Header(None),
):
    _check_api_key(x_api_key)
    contents = await file.read()
    if len(contents) > MAX_FILE_SIZE:
        raise HTTPException(status_code=413, detail="File too large. Maximum 20MB.")
    tmp = UPLOAD_DIR / file.filename
    try:
        tmp.write_bytes(contents)
        result, page_count = detect(tmp, password)
        return {"bank_id": result.bank_id, "confidence": result.confidence, "pages": page_count}
    except ParseError as e:
        raise HTTPException(status_code=422, detail=str(e))
    finally:
        tmp.unlink(missing_ok=True)


@app.post("/parse")
async def parse_endpoint(
    file: UploadFile = File(...),
    password: str = Form(None),
    formats: str = Form("xlsx,csv"),
    x_api_key: str | None = Header(None),
):
    _check_api_key(x_api_key)
    contents = await file.read()
    if len(contents) > MAX_FILE_SIZE:
        raise HTTPException(status_code=413, detail="File too large. Maximum 20MB.")
    tmp = UPLOAD_DIR / file.filename
    try:
        tmp.write_bytes(contents)
        stmt = parse(tmp, password)
        fmt_list = [f.strip() for f in formats.split(",") if f.strip()]
        zip_bytes = export_bundle(stmt, fmt_list)
        stmt_dict = _serialize_statement(stmt)

        return Response(
            content=zip_bytes,
            media_type="application/zip",
            headers={
                "Content-Disposition": "attachment; filename=statement.zip",
                "X-Statement-Meta": b64encode(json.dumps(stmt_dict).encode()).decode("ascii"),
            },
        )
    except ParseError as e:
        raise HTTPException(status_code=422, detail=str(e))
    finally:
        tmp.unlink(missing_ok=True)


@app.post("/parse-with-review")
async def parse_with_review_endpoint(
    file: UploadFile = File(...),
    password: str = Form(None),
    x_api_key: str | None = Header(None),
):
    _check_api_key(x_api_key)
    contents = await file.read()
    if len(contents) > MAX_FILE_SIZE:
        raise HTTPException(status_code=413, detail="File too large. Maximum 20MB.")

    content_type = file.content_type or ""
    if content_type not in ALLOWED_CONTENT_TYPES:
        ext = Path(file.filename or "").suffix.lower()
        if ext not in (".pdf", ".jpg", ".jpeg", ".png"):
            raise HTTPException(status_code=400, detail=f"Unsupported file type: {content_type}")

    tmp = UPLOAD_DIR / file.filename
    try:
        tmp.write_bytes(contents)
        result = parse_with_review(tmp, password)
        return JSONResponse(content=_serialize_parse_result(result))
    except ParseError as e:
        raise HTTPException(status_code=422, detail=str(e))
    finally:
        tmp.unlink(missing_ok=True)


@app.post("/export")
async def export_endpoint(
    body: dict,
    formats: str = Query("xlsx,csv,sage,xero,quickbooks"),
    x_api_key: str | None = Header(None),
):
    _check_api_key(x_api_key)

    try:
        stmt_data = body.get("statement", body)
        stmt = _deserialize_statement(stmt_data)
        fmt_list = [f.strip() for f in formats.split(",") if f.strip()]
        zip_bytes = export_bundle(stmt, fmt_list)

        return Response(
            content=zip_bytes,
            media_type="application/zip",
            headers={
                "Content-Disposition": "attachment; filename=statement.zip",
            },
        )
    except Exception as e:
        raise HTTPException(status_code=422, detail=str(e))


def _deserialize_statement(data: dict) -> Statement:
    from datetime import date as date_type

    transactions = []
    for txn in data.get("transactions", []):
        dt = txn.get("date")
        if isinstance(dt, str):
            dt = date_type.fromisoformat(dt)
        transactions.append(Transaction(
            date=dt,
            description=txn.get("description", ""),
            amount=Decimal(str(txn.get("amount", "0"))),
            debit=Decimal(str(txn["debit"])) if txn.get("debit") is not None else None,
            credit=Decimal(str(txn["credit"])) if txn.get("credit") is not None else None,
            balance=Decimal(str(txn["balance"])) if txn.get("balance") is not None else None,
            category=txn.get("category", ""),
        ))

    period_start = data.get("period_start")
    if isinstance(period_start, str):
        period_start = date_type.fromisoformat(period_start)
    period_end = data.get("period_end")
    if isinstance(period_end, str):
        period_end = date_type.fromisoformat(period_end)

    return Statement(
        bank_id=data.get("bank_id", "generic"),
        account_holder=data.get("account_holder", "Unknown"),
        account_number_masked=data.get("account_number_masked", ""),
        currency=data.get("currency", "ZAR"),
        period_start=period_start,
        period_end=period_end,
        opening_balance=Decimal(str(data["opening_balance"])) if data.get("opening_balance") is not None else None,
        closing_balance=Decimal(str(data["closing_balance"])) if data.get("closing_balance") is not None else None,
        reconciled=data.get("reconciled", False),
        reconciliation_warnings=data.get("reconciliation_warnings", []),
        transactions=transactions,
    )
