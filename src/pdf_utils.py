import re
from collections import Counter
import fitz

def extract_pdf_text(path: str):
    """Extract text page-by-page; remove only obvious repeated top/bottom lines."""
    doc = fitz.open(path)
    page_lines = []
    for page in doc:
        text = page.get_text("text", sort=True)
        lines = [re.sub(r"\s+", " ", x).strip() for x in text.splitlines()]
        lines = [x for x in lines if x]
        page_lines.append(lines)
    doc.close()

    # Detect lines repeated on at least 60% of pages, considering page edges only.
    counts = Counter()
    for lines in page_lines:
        edge = lines[:3] + (lines[-3:] if len(lines) > 3 else [])
        counts.update(set(edge))
    threshold = max(2, int(len(page_lines) * 0.60))
    repeated = {line for line, count in counts.items() if count >= threshold}

    cleaned_pages = []
    for lines in page_lines:
        kept = []
        for i, line in enumerate(lines):
            is_edge = i < 3 or i >= max(0, len(lines) - 3)
            if is_edge and line in repeated:
                continue
            if re.fullmatch(r"(page\s*)?\d+(\s*of\s*\d+)?", line, flags=re.I):
                continue
            kept.append(line)
        cleaned_pages.append("\n".join(kept))
    return "\n\n".join(cleaned_pages)

def extract_pdf_bytes(file_bytes: bytes):
    doc = fitz.open(stream=file_bytes, filetype="pdf")
    page_lines = []
    for page in doc:
        page_lines.append([re.sub(r"\s+", " ", x).strip()
                           for x in page.get_text("text", sort=True).splitlines() if x.strip()])
    doc.close()
    counts = Counter()
    for lines in page_lines:
        counts.update(set(lines[:3] + (lines[-3:] if len(lines) > 3 else [])))
    threshold = max(2, int(len(page_lines) * .60))
    repeated = {k for k,v in counts.items() if v >= threshold}
    out = []
    for lines in page_lines:
        kept = [line for i,line in enumerate(lines)
                if not ((i < 3 or i >= max(0,len(lines)-3)) and line in repeated)
                and not re.fullmatch(r"(page\s*)?\d+(\s*of\s*\d+)?", line, re.I)]
        out.append("\n".join(kept))
    return "\n\n".join(out)
