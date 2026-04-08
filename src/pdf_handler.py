import os
from pdf2image import convert_from_path
from src.logger import get_logger

logger = get_logger()


def validate_pdf(pdf_path):
    if not os.path.exists(pdf_path):
        raise FileNotFoundError(f"PDF file not found: {pdf_path}")

    if not pdf_path.lower().endswith(".pdf"):
        raise ValueError(f"File is not a PDF: {pdf_path}")

    logger.info(f"PDF file validated: {pdf_path}")
    return True


def get_page_count(pdf_path, dpi=300):
    try:
        pages = convert_from_path(pdf_path, dpi=dpi, first_page=1, last_page=1)
        return len(pages)
    except Exception as e:
        logger.error(f"Failed to get page count: {e}")
        raise


def convert_pdf_to_images(pdf_path, dpi=300):
    validate_pdf(pdf_path)

    logger.info(f"Converting PDF to images at {dpi} DPI...")

    try:
        pages = convert_from_path(pdf_path, dpi=dpi)
        logger.info(f"Converted {len(pages)} pages to images")
        return pages
    except Exception as e:
        logger.error(f"Failed to convert PDF: {e}")
        raise


def save_page_image(pil_image, output_dir, page_num, prefix="original"):
    os.makedirs(output_dir, exist_ok=True)
    filename = f"{prefix}_page_{page_num:04d}.png"
    filepath = os.path.join(output_dir, filename)
    pil_image.save(filepath)
    return filepath
