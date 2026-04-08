import os

DEFAULT_DPI = 300
DEFAULT_LANG = "eng"
DEFAULT_OUTPUT = "output/full_text.txt"
DEFAULT_LOG_FILE = "output/ocr_errors.log"

DEFAULT_WORKERS = max(1, (os.cpu_count() or 1) - 1)

ADAPTIVE_THRESH_BLOCKSIZE = 11
ADAPTIVE_THRESH_C = 2
DENOISE_H = 10
SHARPEN_KERNEL = (0, -1, 0, -1, 5, -1, 0, -1, 0)

PAGE_MARKER_FORMAT = "===== PAGE {} =====\n\n"
