from concurrent.futures import ThreadPoolExecutor, as_completed

from src.pdf_handler import render_page, save_page_image, get_page_count
from src.image_processor import preprocess_image
from src.ocr_engine import extract_text_from_image
from src.logger import get_logger

logger = get_logger()


def _process_page(task):
    pdf_path, page_num, dpi, lang, save_images, original_dir, preprocessed_dir = task
    try:
        pil_image = render_page(pdf_path, page_num, dpi=dpi)

        if save_images:
            save_page_image(pil_image, original_dir, page_num, prefix="original")

        preprocessed = preprocess_image(pil_image)

        if save_images:
            save_page_image(
                preprocessed, preprocessed_dir, page_num, prefix="preprocessed"
            )

        text = extract_text_from_image(preprocessed, lang=lang)
        return (page_num, text, None)

    except Exception as e:
        return (page_num, "", str(e))


def ocr_pdf(
    pdf_path,
    dpi=300,
    lang="eng",
    workers=4,
    save_images=False,
    original_dir="output/pages/original",
    preprocessed_dir="output/pages/preprocessed",
    total_pages=None,
    progress_callback=None,
):
    if total_pages is None:
        total_pages = get_page_count(pdf_path)

    tasks = [
        (pdf_path, page_num, dpi, lang, save_images, original_dir, preprocessed_dir)
        for page_num in range(1, total_pages + 1)
    ]

    results = []
    done = 0

    with ThreadPoolExecutor(max_workers=workers) as executor:
        futures = [executor.submit(_process_page, task) for task in tasks]
        for future in as_completed(futures):
            page_num, text, error = future.result()
            if error:
                logger.error(f"Page {page_num} failed: {error}")
            else:
                results.append((page_num, text))
            done += 1
            if progress_callback:
                progress_callback(done, total_pages)

    return results, total_pages
