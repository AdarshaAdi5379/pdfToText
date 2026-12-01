import argparse
import os
import time
from tqdm import tqdm

import config
from src.logger import setup_logger
from src.pdf_handler import validate_pdf, get_page_count
from src.ocr_engine import validate_tesseract
from src.converter import ocr_pdf
from src.exporters import build_pages, export, SUPPORTED_FORMATS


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
        "--format",
        type=str,
        choices=SUPPORTED_FORMATS,
        default="txt",
        help="Output format (default: txt)",
    )
    parser.add_argument(
        "--output",
        type=str,
        default=None,
        help="Output file path (default: output/full_text.<format>)",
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


def main():
    args = parse_args()

    logger = setup_logger()
    logger.info(f"Starting OCR process for {args.pdf}")

    if not validate_tesseract():
        logger.error("Tesseract not properly installed. Exiting.")
        return

    try:
        validate_pdf(args.pdf)
        total_pages = get_page_count(args.pdf)
    except (FileNotFoundError, ValueError) as e:
        logger.error(str(e))
        return

    output_path = args.output or f"output/full_text.{args.format}"

    logger.info(f"Total pages: {total_pages}")
    logger.info(f"Workers: {args.workers}")
    logger.info(f"Language: {args.lang}, DPI: {args.dpi}")
    logger.info(f"Output: {output_path} ({args.format})")

    original_dir = "output/pages/original"
    preprocessed_dir = "output/pages/preprocessed"
    if args.save_images:
        os.makedirs(original_dir, exist_ok=True)
        os.makedirs(preprocessed_dir, exist_ok=True)

    logger.info(f"Processing {total_pages} pages with {args.workers} workers...")
    start_time = time.time()

    with tqdm(total=total_pages, desc="Processing pages", unit="page") as pbar:
        results, total_pages = ocr_pdf(
            args.pdf,
            dpi=args.dpi,
            lang=args.lang,
            workers=args.workers,
            save_images=args.save_images,
            original_dir=original_dir,
            preprocessed_dir=preprocessed_dir,
            total_pages=total_pages,
            progress_callback=lambda done, total: pbar.update(1),
        )

    process_time = time.time() - start_time

    logger.info(f"Writing output to {output_path}...")
    pages = build_pages(results, total_pages)
    export(pages, output_path, fmt=args.format)

    success_count = len(results)
    logger.info(
        f"OCR complete. {success_count}/{total_pages} pages processed successfully in {process_time:.2f}s"
    )

    if success_count < total_pages:
        logger.warning(
            f"{total_pages - success_count} page(s) failed. Check log for details."
        )


if __name__ == "__main__":
    main()
