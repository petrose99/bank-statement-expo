from __future__ import annotations

import logging
from dataclasses import asdict, dataclass, field
from pathlib import Path

import pdfplumber
import pikepdf

from .confidence import DocumentConfidence, compute_confidence
from .detectors import detect_bank, detect_currency, DetectionResult
from .error_detection import detect_errors
from .ocr import is_scanned_pdf, ocr_image_file, ocr_pages, pdf_pages_to_images
from .parsers.registry import get_parser
from .schema import FieldWarning, Statement
from .validation import reconcile

logger = logging.getLogger(__name__)


class ParseError(Exception):
    pass


@dataclass
class ParseResult:
    statement: Statement
    confidence: DocumentConfidence
    warnings: list[FieldWarning] = field(default_factory=list)
    extraction_method: str = "text"
    needs_review: bool = False


def load_pdf(path: str | Path, password: str | None = None) -> pdfplumber.PDF:
    path = Path(path)
    if password:
        decrypted = path.with_suffix(".decrypted.pdf")
        try:
            with pikepdf.open(path, password=password) as pdf:
                pdf.save(decrypted)
            return pdfplumber.open(decrypted)
        finally:
            if decrypted.exists():
                decrypted.unlink()
    try:
        return pdfplumber.open(path)
    except Exception as exc:
        if "password" in str(exc).lower() or "encrypted" in str(exc).lower():
            raise ParseError("PDF is password-protected. Please provide the password.") from exc
        raise


def detect(path: str | Path, password: str | None = None) -> tuple[DetectionResult, int]:
    pdf = load_pdf(path, password)
    with pdf:
        text = "\n".join(
            (p.extract_text() or "") for p in pdf.pages[:2]
        )
        return detect_bank(text), len(pdf.pages)


def _parse_text(pdf: pdfplumber.PDF) -> Statement:
    all_text = ""
    for page in pdf.pages:
        all_text += (page.extract_text() or "") + "\n"

    header_text = "\n".join(
        (p.extract_text() or "") for p in pdf.pages[:2]
    )
    detection = detect_bank(header_text)
    parser = get_parser(detection.bank_id)
    stmt = parser.parse(pdf.pages)
    stmt.currency = detect_currency(all_text)
    stmt = reconcile(stmt)
    return stmt


def _parse_ocr(path: Path, password: str | None = None) -> tuple[Statement, float, list]:
    images = pdf_pages_to_images(path, password)
    ocr_results = ocr_pages(images)

    all_text = "\n".join(text for text, _ in ocr_results)
    avg_confidence = (
        sum(conf for _, conf in ocr_results) / len(ocr_results)
        if ocr_results else 0.0
    )

    if len(all_text.strip()) < 50:
        raise ParseError("OCR could not extract sufficient text from this document.")

    header_text = "\n".join(text for text, _ in ocr_results[:2])
    detection = detect_bank(header_text)

    from .vision import extract_via_vision
    result = extract_via_vision(images, detection.bank_id)
    stmt = reconcile(result.statement)

    return stmt, avg_confidence, images


def _parse_vision(path: Path, password: str | None = None) -> tuple[Statement, dict[str, float]]:
    from .vision import extract_via_vision

    images = pdf_pages_to_images(path, password)
    header_text = ""
    try:
        pdf = load_pdf(path, password)
        with pdf:
            header_text = "\n".join(
                (p.extract_text() or "") for p in pdf.pages[:2]
            )
    except Exception:
        pass

    bank_hint = detect_bank(header_text).bank_id if header_text else None
    result = extract_via_vision(images, bank_hint)
    result.statement = reconcile(result.statement)
    return result.statement, result.field_confidences


def parse(path: str | Path, password: str | None = None) -> Statement:
    """Backward-compatible parse that returns just Statement."""
    result = parse_with_review(path, password)
    return result.statement


def parse_with_review(path: str | Path, password: str | None = None) -> ParseResult:
    path = Path(path)
    suffix = path.suffix.lower()

    if suffix in (".jpg", ".jpeg", ".png"):
        return _parse_image(path)

    pdf = load_pdf(path, password)
    with pdf:
        if len(pdf.pages) == 0:
            raise ParseError("PDF has no pages.")

        if not is_scanned_pdf(pdf):
            stmt = _parse_text(pdf)
            confidence = compute_confidence(stmt, "text")
            warnings = detect_errors(stmt, confidence)
            return ParseResult(
                statement=stmt,
                confidence=confidence,
                warnings=warnings,
                extraction_method="text",
                needs_review=confidence.needs_review,
            )

    logger.info("Scanned PDF detected, trying OCR fallback")
    try:
        stmt, ocr_avg, _ = _parse_ocr(path, password)
        confidence = compute_confidence(stmt, "ocr", {"ocr_avg": ocr_avg})
        warnings = detect_errors(stmt, confidence)
        return ParseResult(
            statement=stmt,
            confidence=confidence,
            warnings=warnings,
            extraction_method="ocr",
            needs_review=confidence.needs_review,
        )
    except Exception as ocr_err:
        logger.info("OCR fallback failed (%s), trying Vision API", ocr_err)

    stmt, vision_scores = _parse_vision(path, password)
    confidence = compute_confidence(stmt, "vision", vision_scores)
    warnings = detect_errors(stmt, confidence)
    return ParseResult(
        statement=stmt,
        confidence=confidence,
        warnings=warnings,
        extraction_method="vision",
        needs_review=confidence.needs_review,
    )


def _parse_image(path: Path) -> ParseResult:
    from PIL import Image

    from .vision import extract_via_vision

    text, _ = ocr_image_file(path)
    bank_hint = detect_bank(text).bank_id if len(text.strip()) >= 50 else None

    img = Image.open(path)
    result = extract_via_vision([img], bank_hint)
    stmt = reconcile(result.statement)
    confidence = compute_confidence(stmt, "vision", result.field_confidences)
    warnings = detect_errors(stmt, confidence)
    return ParseResult(
        statement=stmt,
        confidence=confidence,
        warnings=warnings,
        extraction_method="vision",
        needs_review=confidence.needs_review,
    )
