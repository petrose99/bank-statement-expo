from __future__ import annotations

import io
from pathlib import Path
from typing import TYPE_CHECKING

if TYPE_CHECKING:
    import pdfplumber

from PIL import Image

MIN_TEXT_LENGTH = 50


def is_scanned_pdf(pdf: pdfplumber.PDF) -> bool:
    all_text = ""
    for page in pdf.pages[:3]:
        all_text += (page.extract_text() or "") + "\n"
    return len(all_text.strip()) < MIN_TEXT_LENGTH


def pdf_pages_to_images(path: Path, password: str | None = None) -> list[Image.Image]:
    from pdf2image import convert_from_path

    kwargs: dict = {"dpi": 300}
    if password:
        kwargs["userpw"] = password
    return convert_from_path(str(path), **kwargs)


def ocr_pages(images: list[Image.Image]) -> list[tuple[str, float]]:
    import pytesseract

    results: list[tuple[str, float]] = []
    for img in images:
        data = pytesseract.image_to_data(img, output_type=pytesseract.Output.DICT)
        words = []
        confidences = []
        for i, conf in enumerate(data["conf"]):
            conf_val = int(conf)
            if conf_val > 0:
                words.append(data["text"][i])
                confidences.append(conf_val)
        text = " ".join(words)
        avg_conf = sum(confidences) / len(confidences) / 100.0 if confidences else 0.0
        results.append((text, avg_conf))
    return results


def ocr_image_file(path: Path) -> tuple[str, float]:
    img = Image.open(path)
    results = ocr_pages([img])
    return results[0] if results else ("", 0.0)
