import pytest
from PIL import Image


@pytest.fixture
def sample_pdf(tmp_path):
    """3-page raster PDF built with Pillow (no extra deps)."""
    path = tmp_path / "sample.pdf"
    pages = [Image.new("RGB", (200, 120), "white") for _ in range(3)]
    pages[0].save(path, save_all=True, append_images=pages[1:])
    return str(path)
