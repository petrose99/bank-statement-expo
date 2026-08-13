from __future__ import annotations

import re
from dataclasses import dataclass


@dataclass
class DetectionResult:
    bank_id: str
    confidence: float


BANK_SIGNATURES: list[tuple[str, list[str]]] = [
    # South Africa
    ("fnb", ["first national bank", "fnb", "firstrand"]),
    ("standard_bank", ["standard bank", "sbsa"]),
    ("absa", ["absa bank", "absa"]),
    ("nedbank", ["nedbank"]),
    ("capitec", ["capitec bank", "capitec"]),
    ("investec", ["investec"]),
    ("discovery", ["discovery bank"]),
    ("tymebank", ["tymebank", "tyme bank"]),
    ("african_bank", ["african bank"]),
    # Lesotho
    ("standard_lesotho", ["standard lesotho bank", "standard bank lesotho"]),
    ("nedbank_lesotho", ["nedbank lesotho"]),
    ("fnb_lesotho", ["first national bank lesotho", "fnb lesotho"]),
    ("lesotho_post_bank", ["lesotho post bank", "lesothopost"]),
]

CONFIDENCE_THRESHOLD = 0.4


def detect_bank(text: str) -> DetectionResult:
    """Scan page text for bank signatures. Most specific qualifying match wins."""
    lower = text.lower()
    best_seen = 0.0
    candidates: list[tuple[int, float, str]] = []

    for bank_id, keywords in BANK_SIGNATURES:
        matched = [kw for kw in keywords if kw in lower]
        if not matched:
            continue
        score = len(matched) / len(keywords)
        best_seen = max(best_seen, score)
        if score < CONFIDENCE_THRESHOLD:
            continue
        candidates.append((max(len(kw) for kw in matched), score, bank_id))

    if not candidates:
        return DetectionResult(bank_id="generic", confidence=best_seen)

    specificity, score, bank_id = max(candidates)
    return DetectionResult(bank_id=bank_id, confidence=score)


LSL_PATTERNS = [r"\bLSL\b", r"\bmaloti\b", r"\bloti\b", r"\blisente\b",
                r"\bM\s?[\d,]+\.\d{2}\b"]
ZAR_PATTERNS = [r"\bZAR\b", r"\brands?\b", r"\bR\s?[\d,]+\.\d{2}\b"]


def detect_currency(text: str) -> str:
    """Detect statement currency from document text."""
    lsl = sum(len(re.findall(p, text, re.IGNORECASE)) for p in LSL_PATTERNS)
    zar = sum(len(re.findall(p, text, re.IGNORECASE)) for p in ZAR_PATTERNS)
    return "LSL" if lsl > zar else "ZAR"
