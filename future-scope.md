# Future Scope — Review, Bugs & Modern Stack

Review of the current PDF→OCR tool: what's broken, what's slow, and what modern
tech replaces the old stack. Ranked by impact.

## Status (implemented 2026-11-30)

**Done — §1 bugs + §2 cheap optimizations, on the existing stack, with tests
(`tests/`, 6 passing):**
- B1/B3 — `get_page_count` uses `pdfinfo_from_path` (real count, no double render).
- B2 — removed broken `pytesseract.get_string` function.
- B4/O1 — pages render **one at a time** inside workers (`render_page`), bounded memory.
- B5 — preprocessing reordered: gray → denoise → sharpen → threshold.
- B6 — failed pages now emit an `[OCR FAILED]` placeholder (page markers stay aligned).
- B7 — `requirements.txt` pinned.
- B8 — `validate_pdf` rejects corrupt/unreadable PDFs via `pdfinfo` (encryption is best-effort).
- B9 — OCR errors logged once (in `main`), not twice.
- O4 — removed the global per-page `gc.collect()`.

**Done — feature build (2026-12-01), tests now 18 passing:**
- Multi-format export: `src/exporters.py` (`txt`, `md`, `html`, `json`, `docx`; `export`, `build_pages`).
- Reusable core: `src/converter.py` `ocr_pdf(...)` (threaded, progress callback); CLI + GUI share it.
- Tkinter desktop GUI: `gui.py` — pick PDF, choose format, convert with progress, view all text,
  Copy All / Copy Selection / Save As (thread-safe via queue + `after` polling).
- CLI `--format` flag added; `main.py` refactored onto the shared core.

**Still open / deferred:**
- O3 — skip OCR when the PDF already has a text layer → needs PyMuPDF.
- §3 stack swap (PyMuPDF / RapidOCR / Docling) — deferred: Python 3.14 has no
  reliable wheels for these yet, and it's step 2–3 in the order below.
- O5 (process pool), O6 (JPEG debug images), O7 (confidence re-OCR), deskew.
- §4 Android app.

---

Verified against a real run (`output/ocr_errors.log`, 128-page textbook).

---

## 1. Bugs present (fix first — cheap, real)

| # | Sev | Where | Bug | Evidence / fix |
|---|-----|-------|-----|----------------|
| B1 | **High** | `src/pdf_handler.py:19-25` | `get_page_count()` renders only page 1 (`first_page=1, last_page=1`) and returns `len(pages)` → **always `1`**. | Log shows `Total pages: 1` then `Converted 128 pages`. Progress bar, logs and `tqdm(total=...)` are all wrong. Fix: `from pdf2image import pdfinfo_from_path; pdfinfo_from_path(pdf_path)["Pages"]` — no render. |
| B2 | Med (latent) | `src/ocr_engine.py:23` | `pytesseract.get_string(...)` — **does not exist** in pytesseract. Would `AttributeError` if called. | Verified: `hasattr(pytesseract,'get_string') == False`. Function `extract_text_with_confidence` is unused today, so no crash — but it's dead broken code. Delete it or use `image_to_data` + `image_to_string`. |
| B3 | Med | `src/pdf_handler.py:19` + `:34` | Page 1 is **rendered twice**: once inside `get_page_count`, once inside `convert_pdf_to_images`. | ~0.25s + one bitmap wasted. Goes away with B1's `pdfinfo_from_path`. |
| B4 | Med | `src/pdf_handler.py:28-39` | **All pages held in memory at once** (128 PIL images @ 300 DPI ≈ hundreds of MB–GBs). | OOM risk on large/high-DPI PDFs. Stream instead (see O1). |
| B5 | Low (quality) | `src/image_processor.py:58-65` | Applies `fastNlMeansDenoising` **on a binary image**, then sharpens *after* threshold. NLM is meant for gray/color and is slow; sharpening binary text adds artifacts. | Better: denoise on grayscale → threshold → optional deskew. Test with `--save-images`. |
| B6 | Low | `src/text_writer.py:45-55` | Failed pages are **silently dropped** — page markers jump with no gap notice. | Insert `===== PAGE n =====\n[OCR FAILED]` for failed pages so output stays page-aligned. |
| B7 | Low | `requirements.txt` | **Unpinned** versions → non-reproducible installs. | Pin versions (`pip freeze`). |
| B8 | Low | `src/pdf_handler.py:8-16` | `validate_pdf` only checks existence + `.pdf` suffix. Encrypted/corrupt PDFs fail later, ungracefully. | Try `pdfinfo_from_path` (or open with PyMuPDF) during validation; catch and report cleanly. |
| B9 | Low | `src/ocr_engine.py:13-15` + `main.py:146` | Errors logged **twice** (engine logs ERROR, then `process_page` returns it and `main` logs again). | Log in one place only. |

---

## 2. Performance & memory optimizations

- **O1 — Stream page-by-page, don't load all.** Either `convert_from_path(..., output_folder="tmp", paths_only=True)` (render to disk, OCR lazily) or move to PyMuPDF per-page rendering (`page.get_pixmap()`). Bounds memory to `workers` pages, not total pages. Biggest single win for big PDFs.
- **O2 — Page count without rendering.** `pdfinfo_from_path` / `fitz` metadata. Kills B1+B3.
- **O3 — Skip OCR when a text layer exists.** `fitz` `page.get_text()` → if non-empty, use it directly. Born-digital PDFs become near-instant. (Scanned textbooks have no layer, so OCR still runs — but this makes the tool general.)
- **O4 — Drop per-page `gc.collect()`** (`main.py:78`). GC is global and expensive; CPython refcounting frees the images already. Removing it saves time with no memory cost.
- **O5 — Process-based pool for CPU-bound OCR.** `ThreadPoolExecutor` works because tesseract is a subprocess, but `multiprocessing.Pool` scales OCR across real cores and dodges GIL/memory churn. Keep workers modest on low-RAM machines.
- **O6 — Save debug images as JPEG**, not PNG (`pdf_handler.py:44`) — originals at 300 DPI as PNG are huge.
- **O7 — Confidence-gated re-OCR.** Only rerun the heavy pipeline on low-confidence pages rather than always paying full cost.

---

## 3. Modern tech — what to use instead of the old stack

| Concern | Now (old) | Modern replacement | Why |
|---------|-----------|--------------------|-----|
| PDF render | `pdf2image` + **Poppler CLI** | **PyMuPDF (`fitz`)** or **pypdfium2** | Pure wheels, no system binary, faster, gives **text layer** access (enables O3), metadata + page count free. |
| OCR engine | **Tesseract** (`pytesseract`) | **RapidOCR** (ONNXRuntime, pip-only), **PaddleOCR**, **EasyOCR**, **docTR**, **Surya** | Often more accurate on scans, no external binary, GPU-optional. RapidOCR is the lazy drop-in (no system deps). |
| Whole-document parser | plain `image_to_string` → txt | **Docling** (IBM) or **Marker** (uses Surya) | Converts PDF→**Markdown/JSON with headings, tables, reading order** — the real upgrade for a *textbook* tool. |
| Deskew / de-warp | none | OpenCV `minAreaRect` deskew, or **DocAligner** (dewarp) | Fixes the README's "too skewed" limitation. |
| Language | manual `--lang` | **lingua** / fasttext auto-detect | Pick OCR language automatically. |
| Image ops | OpenCV (heavy) | OpenCV is fine; **Pillow/scikit-image** for light ops | Only worth switching if OpenCV is the only reason for the big dep. |
| Output | `output/full_text.txt` | structured **Markdown/JSON** | Downstream-searchable, preserves structure. |

**Pragmatic upgrade order (YAGNI — cheapest high-impact first):**
1. Fix B1–B4 (page count, double render, memory) — small diffs, no new deps.
2. Swap `pdf2image` → **PyMuPDF** → unlocks O2/O3 (text-layer skip) and drops the Poppler system dep.
3. Swap Tesseract → **RapidOCR** (pip-only, keeps offline). Re-tune preprocessing.
4. If textbook *structure* matters → adopt **Docling** for PDF→Markdown.

Don't adopt PaddleOCR/Surya/Docling until 1–3 are done — they add model downloads, GPU expectations and complexity. Tesseract + a page-streaming fix already gets you 90% there.

---

## 4. If it becomes an Android app

Not a wrapper — the Python CLI (`pytesseract`/`pdf2image` = binaries) won't run
on a phone. Rewrite in Kotlin:

- PDF render → `android.graphics.pdf.PdfRenderer`.
- Preprocess → **OpenCV Android SDK** (same threshold/denoise/sharpen calls; constants port directly).
- OCR → **ML Kit Text Recognition v2** (on-device, free, no model files) or **Tesseract4Android**.
- Concurrency/UI → coroutines + `WorkManager` for background batch (long jobs on a phone need a foreground service, resumable).
- Must stream one page at a time (B4 is fatal on mobile), and add file-picker (SAF) + export/share UI.

---

## Scope note

This doc lists options, not commitments. The bugs in §1 are real and cheap —
fix those regardless of which stack you pick. Everything in §3 beyond step 1 is
optional until the base is correct and fast.

shortcut: reviewing the Python tool only; the Android path in §4 is a pointer, not a build plan.
