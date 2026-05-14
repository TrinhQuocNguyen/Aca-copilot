import sys
import os
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

import re
import json
from datetime import datetime
from pathlib import Path
from typing import Generator

from core.gemini_client import generate_text_streaming, count_tokens
from config import OUTPUT_DIR


# ---------------------------------------------------------------------------
# Prompt builder
# ---------------------------------------------------------------------------

def build_paper_prompt(config: dict, file_contexts: list) -> str:
    """
    Construct the full generation prompt from the UI config dict and any
    extracted file context strings.
    """
    sections_str = ", ".join(config.get("sections", []))
    file_block = ""
    if file_contexts:
        joined = "\n\n---\n\n".join(file_contexts)
        file_block = f"\n\nREFERENCE MATERIALS FROM UPLOADED FILES:\n{joined}"

    return f"""Write a complete {config.get('paper_type', 'Research Article')} in academic English \
with the following specifications:

TITLE: {config.get('title', 'Untitled')}
ACADEMIC FIELD: {config.get('field', 'Computer Science')}
TARGET JOURNAL/CONFERENCE: {config.get('target_journal', 'Not specified')}
CITATION STYLE: {config.get('style', 'Formal Academic')}
TARGET LENGTH: approximately {config.get('word_count', 4000)} words

RESEARCH DESCRIPTION:
{config.get('description', '')}

RESEARCH OBJECTIVES:
{config.get('objectives', '')}

KEY FINDINGS/RESULTS:
{config.get('findings', '')}

KEYWORDS: {config.get('keywords', '')}

SECTIONS TO INCLUDE: {sections_str}
{file_block}

Write the complete paper now. Use proper academic English. Format with Markdown headers \
(## for main sections, ### for subsections). Include an Abstract, all specified sections, \
and a References section with 10–15 plausible academic references in the specified citation style. \
Make the content specific, detailed, and academically rigorous based on the provided information. \
Do NOT include any meta-commentary or preamble—start directly with the paper title and content."""


def build_improve_section_prompt(original_text: str, section_name: str, instructions: str) -> str:
    return f"""You are an expert academic editor. Improve the following section of an academic paper.

SECTION TO IMPROVE: {section_name}

IMPROVEMENT INSTRUCTIONS:
{instructions if instructions else 'Enhance clarity, academic rigor, and flow. Fix any grammatical issues.'}

ORIGINAL TEXT:
{original_text}

Rewrite the section now. Keep all factual content intact while improving writing quality. \
Use proper academic English. Return only the improved section text, formatted with Markdown."""


# ---------------------------------------------------------------------------
# Generation
# ---------------------------------------------------------------------------

def generate_paper_streaming(config: dict, file_contexts: list) -> Generator[str, None, None]:
    """
    Stream the generated paper. Yields incremental markdown text chunks.
    """
    prompt = build_paper_prompt(config, file_contexts)
    accumulated = ""
    for chunk in generate_text_streaming(prompt):
        accumulated += chunk
        yield chunk

    # Return metadata as a special sentinel at the end
    # (caller can detect the __METADATA__ line)
    word_count = len(accumulated.split())
    token_count = count_tokens(accumulated)
    yield f"\n\n__METADATA__:{json.dumps({'words': word_count, 'tokens': token_count})}"


def improve_section_streaming(original_text: str, section_name: str, instructions: str) -> Generator[str, None, None]:
    """
    Stream an improved version of a specific paper section.
    """
    prompt = build_improve_section_prompt(original_text, section_name, instructions)
    for chunk in generate_text_streaming(prompt):
        yield chunk


# ---------------------------------------------------------------------------
# Paper persistence
# ---------------------------------------------------------------------------

def _sanitize_title_for_filename(title: str, max_length: int = 60) -> str:
    """Convert arbitrary paper title text into a Windows-safe filename stem."""
    cleaned = title or "Untitled_Paper"
    # Collapse all whitespace (including newlines/tabs) into single underscores.
    cleaned = re.sub(r"\s+", "_", cleaned.strip())
    # Remove Windows-invalid filename characters.
    cleaned = re.sub(r"[<>:\"/\\|?*]", "", cleaned)
    # Keep alphanumerics, underscore and hyphen only.
    cleaned = re.sub(r"[^\w-]", "", cleaned)
    cleaned = cleaned.strip("._-")
    if not cleaned:
        cleaned = "Untitled_Paper"
    return cleaned[:max_length]

def save_paper(username: str, title: str, content: str, paper_type: str) -> str:
    """
    Save generated paper as a .md file. Returns the file path.
    """
    user_output_dir = os.path.join(OUTPUT_DIR, username)
    os.makedirs(user_output_dir, exist_ok=True)

    safe_title = _sanitize_title_for_filename(title)
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    filename = f"{safe_title}_{timestamp}.md"
    file_path = os.path.join(user_output_dir, filename)

    metadata_header = f"""---
title: {title}
type: {paper_type}
generated_at: {datetime.now().isoformat()}
author_system: AcademicAI Writer
---

"""
    with open(file_path, "w", encoding="utf-8") as f:
        f.write(metadata_header + content)

    return file_path


def list_papers(username: str) -> list:
    """
    List all saved papers for a user.
    Returns list of dicts: {filename, title, path, size_kb, modified, word_count, type}
    """
    user_output_dir = os.path.join(OUTPUT_DIR, username)
    os.makedirs(user_output_dir, exist_ok=True)

    papers = []
    for file_path in sorted(Path(user_output_dir).glob("*.md"), key=lambda p: p.stat().st_mtime, reverse=True):
        try:
            stat = file_path.stat()
            content = file_path.read_text(encoding="utf-8")
            # Parse front matter for title/type
            title = file_path.stem.replace("_", " ")
            paper_type = "Research Article"
            for line in content.splitlines()[:10]:
                if line.startswith("title:"):
                    title = line.split(":", 1)[1].strip()
                if line.startswith("type:"):
                    paper_type = line.split(":", 1)[1].strip()

            word_count = len(content.split())
            papers.append({
                "filename": file_path.name,
                "title": title,
                "path": str(file_path),
                "size_kb": round(stat.st_size / 1024, 1),
                "modified": datetime.fromtimestamp(stat.st_mtime).strftime("%Y-%m-%d %H:%M"),
                "word_count": word_count,
                "type": paper_type,
            })
        except Exception:
            continue

    return papers


def read_paper(file_path: str) -> str:
    """Read and return paper content (strips YAML front matter)."""
    try:
        content = Path(file_path).read_text(encoding="utf-8")
        # Strip YAML front matter block
        if content.startswith("---"):
            end = content.find("---", 3)
            if end != -1:
                content = content[end + 3:].lstrip("\n")
        return content
    except Exception as exc:
        return f"Error reading paper: {exc}"


def delete_paper(file_path: str) -> bool:
    """Delete a paper file. Returns True on success."""
    try:
        os.remove(file_path)
        return True
    except Exception:
        return False


def export_paper_docx(content: str, title: str, output_path: str) -> str:
    """
    Export markdown content to a .docx file.
    Returns the path to the created file.
    """
    from docx import Document
    from docx.shared import Pt, RGBColor
    from docx.enum.text import WD_ALIGN_PARAGRAPH

    doc = Document()

    # Set document style
    style = doc.styles["Normal"]
    style.font.name = "Times New Roman"
    style.font.size = Pt(12)

    lines = content.splitlines()
    for line in lines:
        line = line.rstrip()
        if not line:
            doc.add_paragraph("")
            continue

        if line.startswith("## "):
            heading = doc.add_heading(line[3:], level=1)
            heading.alignment = WD_ALIGN_PARAGRAPH.LEFT
        elif line.startswith("### "):
            heading = doc.add_heading(line[4:], level=2)
        elif line.startswith("#### "):
            heading = doc.add_heading(line[5:], level=3)
        elif line.startswith("# "):
            # Title
            p = doc.add_paragraph()
            run = p.add_run(line[2:])
            run.bold = True
            run.font.size = Pt(16)
            p.alignment = WD_ALIGN_PARAGRAPH.CENTER
        elif line.startswith("**") and line.endswith("**"):
            p = doc.add_paragraph()
            run = p.add_run(line.strip("*"))
            run.bold = True
        else:
            doc.add_paragraph(line)

    doc.save(output_path)
    return output_path


# ---------------------------------------------------------------------------
# Post-processing utilities
# ---------------------------------------------------------------------------

def extract_sections(paper_text: str) -> dict:
    """
    Parse a Markdown paper into a dict of {section_name: content}.
    """
    sections = {}
    current_section = "Preamble"
    current_lines = []

    for line in paper_text.splitlines():
        if line.startswith("## "):
            if current_lines:
                sections[current_section] = "\n".join(current_lines).strip()
            current_section = line[3:].strip()
            current_lines = []
        else:
            current_lines.append(line)

    if current_lines:
        sections[current_section] = "\n".join(current_lines).strip()

    return sections


def compute_reading_time(text: str) -> str:
    """Return estimated reading time string (e.g. '5 min read')."""
    words = len(text.split())
    minutes = max(1, round(words / 200))
    return f"{minutes} min read"
