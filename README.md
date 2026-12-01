# PDF to Text OCR Tool

A fully offline Python tool that extracts readable text from scanned PDF textbooks using Tesseract OCR.

## Features

- **Fully Offline** - No internet or cloud APIs required
- **Multiple Output Formats** - `.txt`, `.md`, `.html`, `.json`, `.docx`
- **Desktop GUI** - Pick a PDF, convert, view all text, copy all or a selection (`gui.py`)
- **Multi-threaded Processing** - Concurrent page processing for faster results
- **Image Preprocessing** - OpenCV pipeline for improved OCR accuracy
- **Progress Display** - Real-time progress with tqdm
- **Error Handling** - Continues on page failures, logs all errors
- **Save Images** - Optionally save original and preprocessed page images for debugging

## System Requirements

### Required System Packages

| OS | Tesseract | Poppler | Additional |
|----|-----------|---------|------------|
| Ubuntu 24.04 | `tesseract-ocr` | `poppler-utils` | `tesseract-ocr-eng` |
| Windows | Tesseract installer | Poppler for Windows | - |
| macOS | `tesseract` via Homebrew | `poppler` via Homebrew | - |

## Installation

### 1. Install System Dependencies

#### Ubuntu 24.04 (Linux) - Primary OS

```bash
# Update package lists
sudo apt update

# Install Tesseract OCR
sudo apt install tesseract-ocr

# Install English language pack
sudo apt install tesseract-ocr-eng

# Install Poppler utilities
sudo apt install poppler-utils

# Verify installations
tesseract --version
pdftoppm -v
```

#### Windows

1. **Install Tesseract OCR**:
   - Download from: https://github.com/UB-Mannheim/tesseract/wiki
   - Install with default settings
   - Add to PATH: `C:\Program Files\Tesseract-OCR`

2. **Install Poppler**:
   - Download from: https://github.com/oschwartz10612/poppler-windows/releases/
   - Extract to a folder (e.g., `C:\poppler`)
   - Add to PATH: `C:\poppler\Library\bin`

3. **Verify installations**:
   ```cmd
   tesseract --version
   pdftoppm -v
   ```

#### macOS

```bash
# Install Homebrew if not installed
/bin/bash -c "$(curl -fsSL https://raw.githubusercontent.com/Homebrew/install/HEAD/install.sh)"

# Install Tesseract and Poppler
brew install tesseract tesseract-lang poppler

# Verify installations
tesseract --version
pdftoppm -v
```

### 2. Install Python Dependencies

```bash
# Create virtual environment (optional but recommended)
python -m venv venv
source venv/bin/activate  # Linux/macOS
# venv\Scripts\activate   # Windows

# Install dependencies
pip install -r requirements.txt
```

## Usage

### Basic Usage

```bash
python main.py --pdf textbook.pdf
```

### Desktop GUI

```bash
python gui.py
```

A window lets you pick a PDF, choose the output format, convert, then **view all
extracted text**, **Copy All**, **Copy Selection**, or **Save As** in the chosen format.

### Choose Output Format

```bash
python main.py --pdf textbook.pdf --format md      # -> output/full_text.md
python main.py --pdf textbook.pdf --format docx    # -> output/full_text.docx
```

Supported formats: `txt`, `md`, `html`, `json`, `docx`.

### Full Options

```bash
python main.py \
    --pdf textbook.pdf \
    --lang eng \
    --dpi 300 \
    --output output/full_text.txt \
    --save-images \
    --workers 4
```

### Command-Line Arguments

| Argument | Type | Default | Description |
|----------|------|---------|-------------|
| `--pdf` | string | (required) | Path to input PDF file |
| `--lang` | string | `eng` | OCR language code |
| `--dpi` | integer | `300` | Resolution for PDF conversion |
| `--format` | choice | `txt` | Output format: `txt`, `md`, `html`, `json`, `docx` |
| `--output` | string | `output/full_text.<format>` | Output file path |
| `--save-images` | flag | disabled | Save page images (original + preprocessed) |
| `--workers` | integer | CPU cores - 1 | Number of worker threads |

### Output Files

```
output/
├── full_text.txt       # Extracted text with page markers
├── ocr_errors.log      # Error log file
└── pages/
    ├── original/       # Raw PDF page renders (if --save-images)
    └── preprocessed/  # Processed images (if --save-images)
```

### Page Marker Format

```
===== PAGE 1 =====

[extracted text content]

===== PAGE 2 =====

[extracted text content]
```

## Example

```bash
# Run with default settings
python main.py --pdf my_textbook.pdf

# Run with custom DPI and save images for debugging
python main.py --pdf my_textbook.pdf --dpi 400 --save-images

# Run with multiple languages (e.g., English + Spanish)
python main.py --pdf my_textbook.pdf --lang eng+spa
```

## Troubleshooting

### Tesseract Not Found

If you get `tesseract: command not found`:
- Ensure Tesseract is installed and in your PATH
- On Linux: `export PATH=$PATH:/usr/bin`
- On Windows: Add to System PATH environment variable

### PDF Conversion Fails

If PDF to image conversion fails:
- Verify Poppler is installed: `pdftoppm -v`
- Check if PDF is not password protected
- Try a different DPI value (e.g., `--dpi 200`)

### OCR Quality Poor

If OCR results are poor:
- Use `--save-images` to inspect preprocessed images
- Adjust DPI: try 400 or 600 for better detail
- Check if PDF pages are too skewed (may need deskewing)

### Memory Issues

If you run out of memory:
- Reduce `--workers` to 1 or 2
- Lower DPI to 150 or 200
- Process in batches

## Requirements

```
pdf2image
pytesseract
opencv-python
Pillow
tqdm
python-docx
```

## License

This tool is provided as-is for local PDF text extraction.# pdfToText
