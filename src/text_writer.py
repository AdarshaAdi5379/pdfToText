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


def write_full_output(results, output_path):
    ensure_output_dir(output_path)

    sorted_results = sorted(results, key=lambda x: x[0])

    with open(output_path, "w", encoding="utf-8") as f:
        for page_num, text in sorted_results:
            page_text = format_page_text(page_num, text)
            f.write(page_text)

    logger.info(f"Full output written to {output_path}")


def read_output_file(output_path):
    if os.path.exists(output_path):
        with open(output_path, "r", encoding="utf-8") as f:
            return f.read()
    return ""
