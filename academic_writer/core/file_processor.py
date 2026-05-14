import sys
import os
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

import io
import chardet
from pathlib import Path
from typing import Optional
from config import MAX_CONTEXT_WORDS


# ---------------------------------------------------------------------------
# Public API
# ---------------------------------------------------------------------------

def process_file(file_path: str) -> dict:
    """
    Read and extract text from a supported file.

    Returns:
        {
            "filename": str,
            "type": str,          # pdf / docx / txt / xlsx / csv
            "page_count": int,
            "word_count": int,
            "content": str,       # full (possibly truncated) text
            "preview": str,       # first 500 characters
            "error": str | None,
        }
    """
    path = Path(file_path)
    ext = path.suffix.lower()
    result = {
        "filename": path.name,
        "type": ext.lstrip("."),
        "page_count": 0,
        "word_count": 0,
        "content": "",
        "preview": "",
        "error": None,
    }

    try:
        if ext == ".pdf":
            _process_pdf(file_path, result)
        elif ext == ".docx":
            _process_docx(file_path, result)
        elif ext == ".txt":
            _process_txt(file_path, result)
        elif ext in (".xlsx", ".xls"):
            _process_xlsx(file_path, result)
        elif ext == ".csv":
            _process_csv(file_path, result)
        else:
            result["error"] = f"Unsupported file type: {ext}"
            return result

        # Truncate to MAX_CONTEXT_WORDS
        words = result["content"].split()
        result["word_count"] = len(words)
        if len(words) > MAX_CONTEXT_WORDS:
            result["content"] = " ".join(words[:MAX_CONTEXT_WORDS]) + "\n\n[... content truncated ...]"
            result["word_count"] = MAX_CONTEXT_WORDS

        result["preview"] = result["content"][:500]

    except Exception as exc:
        result["error"] = str(exc)

    return result


def get_file_size_mb(file_path: str) -> float:
    """Return file size in megabytes."""
    return os.path.getsize(file_path) / (1024 * 1024)


# ---------------------------------------------------------------------------
# Internal processors
# ---------------------------------------------------------------------------

def _process_pdf(file_path: str, result: dict) -> None:
    import fitz  # PyMuPDF

    doc = fitz.open(file_path)
    result["page_count"] = len(doc)
    text_parts = []
    for page_num, page in enumerate(doc, start=1):
        text = page.get_text("text")
        if text.strip():
            text_parts.append(f"[Page {page_num}]\n{text.strip()}")
    doc.close()
    result["content"] = "\n\n".join(text_parts)


def _process_docx(file_path: str, result: dict) -> None:
    from docx import Document
    from docx.oxml.ns import qn

    doc = Document(file_path)
    parts = []

    for para in doc.paragraphs:
        if para.text.strip():
            # Detect heading style
            style_name = para.style.name if para.style else ""
            if "Heading 1" in style_name:
                parts.append(f"\n## {para.text.strip()}\n")
            elif "Heading 2" in style_name:
                parts.append(f"\n### {para.text.strip()}\n")
            elif "Heading 3" in style_name:
                parts.append(f"\n#### {para.text.strip()}\n")
            else:
                parts.append(para.text.strip())

    # Extract tables
    for table in doc.tables:
        rows = []
        for row in table.rows:
            cells = [cell.text.strip() for cell in row.cells]
            rows.append(" | ".join(cells))
        if rows:
            parts.append("\n" + "\n".join(rows) + "\n")

    result["page_count"] = len(doc.sections)
    result["content"] = "\n\n".join(parts)


def _process_txt(file_path: str, result: dict) -> None:
    with open(file_path, "rb") as f:
        raw = f.read()

    detected = chardet.detect(raw)
    encoding = detected.get("encoding") or "utf-8"

    try:
        text = raw.decode(encoding)
    except (UnicodeDecodeError, LookupError):
        text = raw.decode("utf-8", errors="replace")

    result["page_count"] = 1
    result["content"] = text.strip()


def _process_xlsx(file_path: str, result: dict) -> None:
    import pandas as pd

    xl = pd.ExcelFile(file_path)
    parts = []
    for sheet_name in xl.sheet_names:
        df = xl.parse(sheet_name)
        df = df.fillna("")
        parts.append(f"### Sheet: {sheet_name}\n")
        parts.append(df.to_string(index=False))
        parts.append("")

    result["page_count"] = len(xl.sheet_names)
    result["content"] = "\n".join(parts)


def _process_csv(file_path: str, result: dict) -> None:
    import pandas as pd

    # Detect encoding first
    with open(file_path, "rb") as f:
        raw = f.read(10000)
    detected = chardet.detect(raw)
    encoding = detected.get("encoding") or "utf-8"

    try:
        df = pd.read_csv(file_path, encoding=encoding)
    except Exception:
        df = pd.read_csv(file_path, encoding="utf-8", errors="replace")

    df = df.fillna("")
    result["page_count"] = 1
    result["content"] = df.to_string(index=False)
