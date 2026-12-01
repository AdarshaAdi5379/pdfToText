import json
import html
from docx import Document

from src.text_writer import create_page_marker, format_page_text

SUPPORTED_FORMATS = ["txt", "md", "html", "json", "docx"]


def build_pages(results, total_pages):
    text_by_page = {page_num: text for page_num, text in results}
    return [(page_num, text_by_page.get(page_num)) for page_num in range(1, total_pages + 1)]


def to_text(pages, title="Extracted Text"):
    out = []
    for page_num, text in pages:
        if text is None:
            out.append(f"{create_page_marker(page_num)}[OCR FAILED]\n")
        else:
            out.append(format_page_text(page_num, text))
    return "".join(out)


def to_markdown(pages, title="Extracted Text"):
    out = [f"# {title}\n"]
    for page_num, text in pages:
        out.append(f"\n## Page {page_num}\n\n")
        body = "_[OCR FAILED]_" if text is None else text
        out.append(body + "\n")
    return "".join(out)


def to_html(pages, title="Extracted Text"):
    sections = "".join(
        f"<section><h2>Page {page_num}</h2><pre>"
        f"{html.escape(text if text is not None else '[OCR FAILED]')}</pre></section>\n"
        for page_num, text in pages
    )
    return (
        "<!doctype html><html><head><meta charset='utf-8'>"
        f"<title>{html.escape(title)}</title>"
        "<style>body{font-family:sans-serif;max-width:820px;margin:auto;padding:1rem}"
        "pre{white-space:pre-wrap;word-wrap:break-word}</style></head><body>"
        f"<h1>{html.escape(title)}</h1>\n{sections}</body></html>"
    )


def to_json(pages, title="Extracted Text"):
    data = [{"page": page_num, "text": text if text is not None else ""} for page_num, text in pages]
    return json.dumps(data, ensure_ascii=False, indent=2)


def save_docx(pages, path, title="Extracted Text"):
    doc = Document()
    doc.add_heading(title, level=1)
    for page_num, text in pages:
        doc.add_heading(f"Page {page_num}", level=2)
        doc.add_paragraph(text if text is not None else "[OCR FAILED]")
    doc.save(path)


_RENDERERS = {
    "txt": to_text,
    "md": to_markdown,
    "markdown": to_markdown,
    "html": to_html,
    "json": to_json,
}


def export(pages, path, fmt="txt", title="Extracted Text"):
    fmt = fmt.lower()
    if fmt == "docx":
        save_docx(pages, path, title)
        return path
    if fmt not in _RENDERERS:
        raise ValueError(f"Unsupported format: {fmt}")
    text = _RENDERERS[fmt](pages, title)
    with open(path, "w", encoding="utf-8") as f:
        f.write(text)
    return path
