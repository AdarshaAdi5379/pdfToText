import pytesseract
from PIL import Image
from src.logger import get_logger

logger = get_logger()


def extract_text_from_image(pil_image, lang="eng"):
    try:
        text = pytesseract.image_to_string(pil_image, lang=lang)
        logger.debug(f"Extracted {len(text)} characters from image")
        return text
    except Exception as e:
        logger.error(f"OCR failed: {e}")
        raise


def extract_text_with_confidence(pil_image, lang="eng"):
    try:
        data = pytesseract.image_to_data(
            pil_image, lang=lang, output_type=pytesseract.Output.DICT
        )
        text = pytesseract.get_string(pil_image, lang=lang)
        logger.debug(f"Extracted text with confidence data")
        return text, data
    except Exception as e:
        logger.error(f"OCR with confidence failed: {e}")
        raise


def validate_tesseract():
    try:
        version = pytesseract.get_tesseract_version()
        logger.info(f"Tesseract version: {version}")
        return True
    except Exception as e:
        logger.error(f"Tesseract not found: {e}")
        return False
