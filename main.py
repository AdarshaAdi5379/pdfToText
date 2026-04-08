import argparse
import os
import gc
import time
from concurrent.futures import ThreadPoolExecutor, as_completed
from tqdm import tqdm

import config
from src.logger import setup_logger, get_logger
from src.pdf_handler import (
    validate_pdf,
    convert_pdf_to_images,
    get_page_count,
    save_page_image,
)
from src.image_processor import preprocess_image
from src.ocr_engine import extract_text_from_image, validate_tesseract
from src.text_writer import write_full_output


def parse_args():
    parser = argparse.ArgumentParser(
        description="Local OCR Tool for Scanned PDF Text Extraction"
    )
    parser.add_argument(
        "--pdf", type=str, required=True, help="Path to the input PDF file"
    )
    parser.add_argument(
        "--lang",
        type=str,
        default=config.DEFAULT_LANG,
        help="OCR language (default: eng)",
    )
    parser.add_argument(
        "--dpi",
        type=int,
        default=config.DEFAULT_DPI,
        help="DPI for PDF conversion (default: 300)",
    )
    parser.add_argument(
        "--output",
        type=str,
        default=config.DEFAULT_OUTPUT,
        help="Output text file path (default: output/full_text.txt)",
    )
    parser.add_argument(
        "--save-images",
        action="store_true",
        help="Save page images (original and preprocessed)",
    )
    parser.add_argument(
        "--workers",
        type=int,
        default=config.DEFAULT_WORKERS,
        help=f"Number of worker threads (default: {config.DEFAULT_WORKERS})",
    )
    return parser.parse_args()


def process_page(args_tuple):
    page_num, pil_image, lang, save_images, original_dir, preprocessed_dir = args_tuple

    try:
        if save_images:
            save_page_image(pil_image, original_dir, page_num, prefix="original")

        preprocessed = preprocess_image(pil_image)

        if save_images:
            save_page_image(
                preprocessed, preprocessed_dir, page_num, prefix="preprocessed"
            )

        text = extract_text_from_image(preprocessed, lang=lang)

        del pil_image
        del preprocessed
        gc.collect()

        return (page_num, text, None)

    except Exception as e:
        return (page_num, "", str(e))


def main():
    args = parse_args()

    logger = setup_logger()
    logger.info(f"Starting OCR process for {args.pdf}")

    if not validate_tesseract():
        logger.error("Tesseract not properly installed. Exiting.")
        return

    try:
        validate_pdf(args.pdf)
    except (FileNotFoundError, ValueError) as e:
        logger.error(str(e))
        return

    total_pages = get_page_count(args.pdf, dpi=args.dpi)
    logger.info(f"Total pages: {total_pages}")
    logger.info(f"Workers: {args.workers}")
    logger.info(f"Language: {args.lang}, DPI: {args.dpi}")

    os.makedirs("output/pages/original", exist_ok=True)
    os.makedirs("output/pages/preprocessed", exist_ok=True)

    logger.info("Converting PDF pages to images...")
    start_time = time.time()
    pages = convert_pdf_to_images(args.pdf, dpi=args.dpi)
    convert_time = time.time() - start_time
    logger.info(f"PDF conversion completed in {convert_time:.2f}s")

    original_dir = "output/pages/original"
    preprocessed_dir = "output/pages/preprocessed"

    logger.info(f"Processing {total_pages} pages with {args.workers} workers...")

    task_args = [
        (
            idx + 1,
            pages[idx],
            args.lang,
            args.save_images,
            original_dir,
            preprocessed_dir,
        )
        for idx in range(len(pages))
    ]

    results = []
    failed_count = 0

    start_time = time.time()

    with ThreadPoolExecutor(max_workers=args.workers) as executor:
        futures = {executor.submit(process_page, task): task[0] for task in task_args}

        with tqdm(total=total_pages, desc="Processing pages", unit="page") as pbar:
            for future in as_completed(futures):
                page_num, text, error = future.result()

                if error:
                    logger.error(f"Page {page_num} failed: {error}")
                    failed_count += 1
                else:
                    results.append((page_num, text))

                pbar.update(1)

    process_time = time.time() - start_time

    logger.info(f"Writing output to {args.output}...")
    write_full_output(results, args.output)

    success_count = len(results)
    logger.info(
        f"OCR complete. {success_count}/{total_pages} pages processed successfully in {process_time:.2f}s"
    )

    if failed_count > 0:
        logger.warning(f"{failed_count} page(s) failed. Check log for details.")


if __name__ == "__main__":
    main()
