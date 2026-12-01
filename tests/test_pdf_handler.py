import pytest
from src.pdf_handler import get_page_count, render_page, validate_pdf


def test_page_count_is_real_not_one(sample_pdf):
    assert get_page_count(sample_pdf) == 3


def test_render_page_returns_single_image(sample_pdf):
    image = render_page(sample_pdf, 2, dpi=72)
    assert image.size == (200, 120)
    assert image.mode == "RGB"


def test_validate_pdf_rejects_missing_file(tmp_path):
    with pytest.raises(FileNotFoundError):
        validate_pdf(str(tmp_path / "nope.pdf"))


def test_validate_pdf_rejects_non_pdf(tmp_path):
    bad = tmp_path / "note.txt"
    bad.write_text("hi")
    with pytest.raises(ValueError):
        validate_pdf(str(bad))
