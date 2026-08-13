from __future__ import annotations

from dataclasses import dataclass, field

from .schema import Statement

AUTO_THRESHOLD = 0.85


@dataclass
class FieldConfidence:
    field_name: str
    value: str | None
    confidence: float
    source: str


@dataclass
class DocumentConfidence:
    overall: float
    fields: dict[str, FieldConfidence] = field(default_factory=dict)
    extraction_method: str = "text"

    @property
    def needs_review(self) -> bool:
        return self.overall < AUTO_THRESHOLD


def compute_confidence(
    stmt: Statement,
    method: str,
    raw_scores: dict[str, float] | None = None,
) -> DocumentConfidence:
    scores = raw_scores or {}
    fields: dict[str, FieldConfidence] = {}

    if method == "text":
        base = 0.95
        penalty = len(stmt.reconciliation_warnings) * 0.05
        base = max(0.5, base - penalty)

        for name, val in [
            ("account_holder", stmt.account_holder),
            ("account_number", stmt.account_number_masked),
            ("opening_balance", str(stmt.opening_balance) if stmt.opening_balance is not None else None),
            ("closing_balance", str(stmt.closing_balance) if stmt.closing_balance is not None else None),
            ("period_start", str(stmt.period_start) if stmt.period_start else None),
            ("period_end", str(stmt.period_end) if stmt.period_end else None),
        ]:
            conf = base if val and val != "Unknown" and val != "" else 0.3
            fields[name] = FieldConfidence(name, val, conf, "text")

        if stmt.reconciled:
            for f in fields.values():
                f.confidence = min(1.0, f.confidence + 0.05)

        overall = sum(f.confidence for f in fields.values()) / max(len(fields), 1)

    elif method == "ocr":
        for name, val in [
            ("account_holder", stmt.account_holder),
            ("account_number", stmt.account_number_masked),
            ("opening_balance", str(stmt.opening_balance) if stmt.opening_balance is not None else None),
            ("closing_balance", str(stmt.closing_balance) if stmt.closing_balance is not None else None),
            ("period_start", str(stmt.period_start) if stmt.period_start else None),
            ("period_end", str(stmt.period_end) if stmt.period_end else None),
        ]:
            raw = scores.get(name, scores.get("ocr_avg", 0.6))
            conf = raw if val and val != "Unknown" and val != "" else 0.2
            fields[name] = FieldConfidence(name, val, conf, "ocr")

        overall = sum(f.confidence for f in fields.values()) / max(len(fields), 1)

    elif method == "vision":
        for name, val in [
            ("account_holder", stmt.account_holder),
            ("account_number", stmt.account_number_masked),
            ("opening_balance", str(stmt.opening_balance) if stmt.opening_balance is not None else None),
            ("closing_balance", str(stmt.closing_balance) if stmt.closing_balance is not None else None),
            ("period_start", str(stmt.period_start) if stmt.period_start else None),
            ("period_end", str(stmt.period_end) if stmt.period_end else None),
        ]:
            conf = scores.get(name, 0.5)
            fields[name] = FieldConfidence(name, val, conf, "vision")

        overall = sum(f.confidence for f in fields.values()) / max(len(fields), 1)
    else:
        overall = 0.0

    return DocumentConfidence(
        overall=round(overall, 3),
        fields=fields,
        extraction_method=method,
    )
