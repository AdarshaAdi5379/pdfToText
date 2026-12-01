from PIL import Image
from src.image_processor import preprocess_image


def test_preprocess_keeps_size_and_returns_image():
    src = Image.new("RGB", (120, 80), "white")
    out = preprocess_image(src)
    assert isinstance(out, Image.Image)
    assert out.size == (120, 80)
