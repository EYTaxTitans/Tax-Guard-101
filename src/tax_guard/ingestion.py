from __future__ import annotations

import os
import re
from pathlib import Path
from typing import Dict, List

import pandas as pd
from docx import Document
from pypdf import PdfReader


def extract_text_from_file(file_path: str) -> str:
    path = Path(file_path)
    suffix = path.suffix.lower()

    try:
        if suffix in (".xlsx", ".xls"):
            df = pd.read_excel(path)
            return df.to_string(index=False)
        if suffix == ".csv":
            df = pd.read_csv(path)
            return df.to_string(index=False)
        if suffix == ".docx":
            doc = Document(path)
            return "\n".join(p.text for p in doc.paragraphs if p.text)
        if suffix == ".pdf":
            reader = PdfReader(path)
            texts = []
            for page in reader.pages:
                texts.append(page.extract_text() or "")
            return "\n".join(texts)
        if suffix == ".txt":
            return path.read_text(encoding="utf-8", errors="ignore")
        # Unknown extension — try reading as plain text
        return path.read_text(encoding="utf-8", errors="ignore")
    except Exception:
        # File is corrupt, empty, or not a real document — return empty string
        # so the rest of the pipeline continues without crashing.
        return ""


def parse_records(file_path: str) -> Dict[str, List[Dict[str, str]]]:
    text = extract_text_from_file(file_path)
    items = []
    for line in text.splitlines():
        if not line.strip():
            continue
        parts = [p.strip() for p in re.split(r"\s{2,}|	", line) if p.strip()]
        if len(parts) >= 2:
            items.append({"label": parts[0], "value": " ".join(parts[1:])})

    return {
        "extracted": items[:40],
        "source": Path(file_path).name,
    }
