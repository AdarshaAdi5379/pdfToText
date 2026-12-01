import pytesseract
from src.logger import get_logger

logger = get_logger()


def extract_text_from_image(pil_image, lang="eng"):
    text = pytesseract.image_to_string(pil_image, lang=lang)
    logger.debug(f"Extracted {len(text)} characters from image")
    return text


def validate_tesseract():
    try:
        version = pytesseract.get_tesseract_version()
        logger.info(f"Tesseract version: {version}")
        return True
    except Exception as e:
        logger.error(f"Tesseract not found: {e}")
        return False
