import os
from pdf2image import convert_from_path, pdfinfo_from_path
from pdf2image.exceptions import PDFPageCountError, PDFSyntaxError
from src.logger import get_logger

logger = get_logger()


def validate_pdf(pdf_path):
    if not os.path.exists(pdf_path):
        raise FileNotFoundError(f"PDF file not found: {pdf_path}")

    if not pdf_path.lower().endswith(".pdf"):
        raise ValueError(f"File is not a PDF: {pdf_path}")

    try:
        pdfinfo_from_path(pdf_path)
    except (PDFPageCountError, PDFSyntaxError) as e:
        raise ValueError(f"File is not a readable PDF: {pdf_path} ({e})")

    logger.info(f"PDF file validated: {pdf_path}")
    return True


def get_page_count(pdf_path):
    try:
        return pdfinfo_from_path(pdf_path)["Pages"]
    except (PDFPageCountError, PDFSyntaxError) as e:
        logger.error(f"Failed to get page count: {e}")
        raise ValueError(f"Could not read page count from PDF: {pdf_path} ({e})")


def render_page(pdf_path, page_num, dpi=300):
    pages = convert_from_path(
        pdf_path, dpi=dpi, first_page=page_num, last_page=page_num
    )
    return pages[0]


def save_page_image(pil_image, output_dir, page_num, prefix="original"):
    os.makedirs(output_dir, exist_ok=True)
    filename = f"{prefix}_page_{page_num:04d}.png"
    filepath = os.path.join(output_dir, filename)
    pil_image.save(filepath)
    return filepath
