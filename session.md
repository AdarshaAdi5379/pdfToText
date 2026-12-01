# Session Notes — pdf-conv

## Project

Local, fully-offline PDF → text OCR tool (Python). Originally a CLI wrapping
`pdf2image` + Tesseract + an OpenCV preprocessing pipeline. Repo:
`/home/adarsha/Desktop/projects/pdf-conv`. Python 3.14.2.

## Session timeline (user requests)

1. "read the project" → explored repo, summarized architecture.
2. "build as Android app? don't code" → feasibility analysis; native Kotlin rewrite
   recommended, no code changed.
3. (plan mode) "review + bugs + new tech, write future-scope.md" → created
   `future-scope.md` with §1 bugs, §2 optimizations, §3 modern-stack swaps, §4
   Android pointer.
4. "implement step by step, use required skill" → loaded `tdd`, implemented
   Phase 1 (bug fixes + cheap optimizations) on existing stack; tests added.
5. "I want PDF → .md + other convertible formats, plus show-all/copy-all/copy-selection"
   → user picked **Desktop GUI (Tkinter)**. Started building (modules written,
   GUI/main/tests not yet finished).
6. "update session details in session.md" → this file.

## Phase 1 implemented (bug fixes + optimizations)

| Item | File | Change |
|------|------|--------|
| B1/B3 | `src/pdf_handler.py` | `get_page_count` uses `pdfinfo_from_path` (real count, no double render). |
| B2 | `src/ocr_engine.py` | deleted broken `pytesseract.get_string` function. |
| B4/O1 | `src/pdf_handler.py`, `main.py` | added `render_page`; pages render one-at-a-time inside workers (memory bounded). |
| B5 | `src/image_processor.py` | reordered: gray → denoise → sharpen → threshold. |
| B6 | `src/text_writer.py` | `write_full_output(..., total_pages=...)` emits `[OCR FAILED]` placeholder. |
| B7 | `requirements.txt` | pinned versions. |
| B8 | `src/pdf_handler.py` | `validate_pdf` rejects corrupt/unreadable PDFs via `pdfinfo`. |
| B9 | `src/ocr_engine.py`, `main.py` | error logged once. |
| O4 | `main.py` | removed per-page global `gc.collect()`. |

`src/__init__.py` updated exports.

## New modules (in progress)

- `src/converter.py` — reusable `ocr_pdf(...)` core (threaded, progress callback) used by
  both CLI and GUI; `_process_page` moved here to avoid duplication.
- `src/exporters.py` — `build_pages`, `to_text`, `to_markdown`, `to_html`, `to_json`,
  `save_docx`, `export`, `SUPPORTED_FORMATS = [txt, md, html, json, docx]`.

## Tests

- `tests/conftest.py`, `test_pdf_handler.py`, `test_text_writer.py`,
  `test_image_processor.py`, `test_exporters.py`, `test_converter.py` → **18 passing**.

## Feature build (completed 2026-12-01)

- `src/exporters.py` — `txt`/`md`/`html`/`json`/`docx` export (`export`, `build_pages`,
  `to_text`/`to_markdown`/`to_html`/`to_json`/`save_docx`, `SUPPORTED_FORMATS`).
- `src/converter.py` — `ocr_pdf(...)` shared threaded core with progress callback.
- `gui.py` — Tkinter desktop app: pick PDF, format dropdown, DPI/lang/workers,
  progress bar, full-text view, Copy All / Copy Selection / Save As. Thread-safe
  via queue + `after` polling.
- `main.py` — refactored onto `converter` + `exporters`; added `--format`; `--output`
  defaults to `output/full_text.<format>`.
- README updated (formats, GUI, `--format`); `requirements.txt` adds `python-docx`.
- Verified: 18 tests pass; CLI `--format md` produces Markdown; GUI constructs/destroys OK.

## Still open (deferred)

- O3 text-layer skip + §3 stack swap (PyMuPDF/RapidOCR/Docling) — blocked on Py3.14 wheels.
- O5 process pool, O6 JPEG debug images, O7 confidence re-OCR, deskew.
- §4 Android app.

## Key decisions

- Stayed on existing stack (pdf2image + pytesseract) — Python 3.14 has no reliable
  wheels for PyMuPDF/RapidOCR yet; stack swap deferred (doc steps 2–3).
- Tkinter chosen for the GUI (stdlib, zero new deps; DISPLAY available).
- No git commits made (user did not request).

## Risks / notes

- Per-page rendering spawns one `pdftoppm` per page (small overhead) for the big
  memory win.
- Encrypted-PDF detection is best-effort (pdfinfo may not raise).
- `__pycache__` changes are untracked bytecode artifacts; ignore.

## Files touched this session

Modified: `main.py`, `requirements.txt`, `README.md`, `src/__init__.py`,
`src/pdf_handler.py`, `src/ocr_engine.py`, `src/image_processor.py`,
`src/text_writer.py`, `src/exporters.py`, `future-scope.md`.

Created: `tests/` (6 files), `src/converter.py`, `src/exporters.py`, `gui.py`,
`session.md`.
