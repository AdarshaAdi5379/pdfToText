import os
import config
from src.logger import get_logger

logger = get_logger()


def ensure_output_dir(output_path):
    output_dir = os.path.dirname(output_path)
    if output_dir:
        os.makedirs(output_dir, exist_ok=True)
    logger.debug(f"Output directory ensured: {output_dir or 'current directory'}")


def write_text_to_file(text, output_path, page_num=None):
    ensure_output_dir(output_path)

    with open(output_path, "w", encoding="utf-8") as f:
        f.write(text)

    if page_num:
        logger.debug(f"Written text for page {page_num} to {output_path}")
    else:
        logger.debug(f"Written full text to {output_path}")


def append_text_to_file(text, output_path):
    ensure_output_dir(output_path)

    with open(output_path, "a", encoding="utf-8") as f:
        f.write(text)

    logger.debug(f"Appended text to {output_path}")


def create_page_marker(page_num):
    return config.PAGE_MARKER_FORMAT.format(page_num)


def format_page_text(page_num, text):
    marker = create_page_marker(page_num)
    return f"{marker}{text}\n"


def write_full_output(results, output_path, total_pages=None):
    ensure_output_dir(output_path)

    text_by_page = {page_num: text for page_num, text in results}

    if total_pages is None:
        total_pages = max(text_by_page, default=0)

    with open(output_path, "w", encoding="utf-8") as f:
        for page_num in range(1, total_pages + 1):
            text = text_by_page.get(page_num)
            if text is None:
                f.write(f"{create_page_marker(page_num)}[OCR FAILED]\n\n")
            else:
                f.write(format_page_text(page_num, text))

    logger.info(f"Full output written to {output_path}")


def read_output_file(output_path):
    if os.path.exists(output_path):
        with open(output_path, "r", encoding="utf-8") as f:
            return f.read()
    return ""
