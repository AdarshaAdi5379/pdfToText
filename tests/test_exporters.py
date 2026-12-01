import json
import pytest
from src.exporters import build_pages, export, to_text, to_markdown, SUPPORTED_FORMATS


def test_build_pages_marks_missing_as_none():
    pages = build_pages([(1, "a"), (3, "c")], 3)
    assert [n for n, _ in pages] == [1, 2, 3]
    assert pages[1][1] is None


def test_to_text_keeps_markers_and_placeholder():
    pages = build_pages([(1, "alpha")], 2)
    text = to_text(pages)
    assert "===== PAGE 1 =====" in text
    assert "alpha" in text
    assert "===== PAGE 2 =====" in text
    assert "[OCR FAILED]" in text


@pytest.mark.parametrize("fmt", ["md", "html", "json"])
def test_text_formats_have_all_pages(tmp_path, fmt):
    pages = build_pages([(1, "hello")], 2)
    out = tmp_path / f"out.{fmt}"
    export(pages, str(out), fmt)
    content = out.read_text(encoding="utf-8")
    assert "Page 1" in content or '"page": 1' in content
    assert "Page 2" in content or '"page": 2' in content


def test_export_json_is_valid_and_ordered(tmp_path):
    pages = build_pages([(1, "hi"), (2, "yo")], 2)
    out = tmp_path / "out.json"
    export(pages, str(out), "json")
    data = json.loads(out.read_text(encoding="utf-8"))
    assert data == [{"page": 1, "text": "hi"}, {"page": 2, "text": "yo"}]


def test_export_docx_writes_nonempty_file(tmp_path):
    pages = build_pages([(1, "hi")], 1)
    out = tmp_path / "out.docx"
    export(pages, str(out), "docx")
    assert out.exists() and out.stat().st_size > 0


def test_export_unknown_format_raises(tmp_path):
    with pytest.raises(ValueError):
        export([(1, "x")], str(tmp_path / "o.bin"), "pdf")


def test_supported_formats_include_core():
    for fmt in ["txt", "md", "html", "json", "docx"]:
        assert fmt in SUPPORTED_FORMATS


def test_markdown_blank_page_is_not_marked_failed():
    md = to_markdown([(1, ""), (2, None)])
    page1, page2 = md.split("## Page 2")
    assert "[OCR FAILED]" not in page1
    assert "[OCR FAILED]" in page2
