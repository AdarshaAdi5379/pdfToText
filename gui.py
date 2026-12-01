import os
import queue
import threading
import tkinter as tk
from tkinter import ttk, filedialog, messagebox, scrolledtext

import config
from src.logger import setup_logger
from src.pdf_handler import validate_pdf, get_page_count
from src.ocr_engine import validate_tesseract
from src.converter import ocr_pdf
from src.exporters import build_pages, to_text, export, SUPPORTED_FORMATS


class App:
    def __init__(self, root):
        self.root = root
        self.pdf_path = None
        self.pages = []
        self.queue = queue.Queue()
        self._build_ui()
        self.root.after(100, self._poll)

    def _build_ui(self):
        self.root.title("PDF to Markdown / Text Converter")
        self.root.geometry("980x720")

        controls = ttk.Frame(self.root, padding=8)
        controls.pack(fill="x")

        ttk.Button(controls, text="Choose PDF...", command=self.choose_pdf).grid(
            row=0, column=0, padx=4, pady=2, sticky="w"
        )
        self.pdf_label = ttk.Label(controls, text="No file selected", foreground="#555")
        self.pdf_label.grid(row=0, column=1, columnspan=7, sticky="w")

        ttk.Label(controls, text="Format:").grid(row=1, column=0, sticky="e", padx=4)
        self.format_var = tk.StringVar(value="md")
        ttk.Combobox(
            controls,
            textvariable=self.format_var,
            values=SUPPORTED_FORMATS,
            state="readonly",
            width=8,
        ).grid(row=1, column=1, sticky="w")

        ttk.Label(controls, text="DPI:").grid(row=1, column=2, sticky="e", padx=4)
        self.dpi_var = tk.StringVar(value=str(config.DEFAULT_DPI))
        ttk.Entry(controls, textvariable=self.dpi_var, width=6).grid(
            row=1, column=3, sticky="w"
        )

        ttk.Label(controls, text="Lang:").grid(row=1, column=4, sticky="e", padx=4)
        self.lang_var = tk.StringVar(value=config.DEFAULT_LANG)
        ttk.Entry(controls, textvariable=self.lang_var, width=8).grid(
            row=1, column=5, sticky="w"
        )

        ttk.Label(controls, text="Workers:").grid(row=1, column=6, sticky="e", padx=4)
        self.workers_var = tk.StringVar(value=str(config.DEFAULT_WORKERS))
        ttk.Entry(controls, textvariable=self.workers_var, width=5).grid(
            row=1, column=7, sticky="w"
        )

        self.convert_btn = ttk.Button(
            controls, text="Convert", command=self.start_convert, state="disabled"
        )
        self.convert_btn.grid(row=1, column=8, padx=8)

        prog = ttk.Frame(self.root, padding=(8, 0))
        prog.pack(fill="x")
        self.progress = ttk.Progressbar(prog, mode="determinate")
        self.progress.pack(side="left", fill="x", expand=True, padx=(0, 8))
        self.status = ttk.Label(prog, text="Idle", width=22)
        self.status.pack(side="left")

        self.text = scrolledtext.ScrolledText(
            self.root, wrap="word", font=("TkFixedFont", 11)
        )
        self.text.pack(fill="both", expand=True, padx=8, pady=8)
        self.text.config(state="disabled")

        actions = ttk.Frame(self.root, padding=8)
        actions.pack(fill="x")
        ttk.Button(actions, text="Copy All", command=self.copy_all).pack(
            side="left", padx=4
        )
        ttk.Button(actions, text="Copy Selection", command=self.copy_selection).pack(
            side="left", padx=4
        )
        ttk.Button(actions, text="Save As...", command=self.save_as).pack(
            side="left", padx=4
        )

    def choose_pdf(self):
        path = filedialog.askopenfilename(
            title="Select PDF",
            filetypes=[("PDF files", "*.pdf"), ("All files", "*.*")],
        )
        if not path:
            return
        self.pdf_path = path
        self.pdf_label.config(text=os.path.basename(path), foreground="#000")
        self.convert_btn.config(state="normal")

    def start_convert(self):
        if not self.pdf_path:
            return
        try:
            dpi = int(self.dpi_var.get())
            workers = int(self.workers_var.get())
        except ValueError:
            messagebox.showerror("Invalid input", "DPI and workers must be integers.")
            return
        lang = self.lang_var.get().strip() or "eng"

        if not validate_tesseract():
            messagebox.showerror(
                "Tesseract missing", "Tesseract OCR is not installed or not on PATH."
            )
            return
        try:
            validate_pdf(self.pdf_path)
            total = get_page_count(self.pdf_path)
        except Exception as e:
            messagebox.showerror("Invalid PDF", str(e))
            return

        self.convert_btn.config(state="disabled")
        self._set_text("")
        self.progress.config(maximum=total, value=0)
        self._set_status(f"0/{total} pages")

        threading.Thread(
            target=self._worker, args=(dpi, lang, workers, total), daemon=True
        ).start()

    def _worker(self, dpi, lang, workers, total):
        try:
            results, tot = ocr_pdf(
                self.pdf_path,
                dpi=dpi,
                lang=lang,
                workers=workers,
                total_pages=total,
                progress_callback=lambda done, t: self.queue.put(("progress", done, t)),
            )
            pages = build_pages(results, tot)
            self.queue.put(("done", pages, to_text(pages), tot))
        except Exception as e:
            self.queue.put(("error", str(e)))

    def _poll(self):
        try:
            while True:
                msg = self.queue.get_nowait()
                kind = msg[0]
                if kind == "progress":
                    _, done, total = msg
                    self.progress.config(value=done)
                    self._set_status(f"{done}/{total} pages")
                elif kind == "done":
                    _, pages, plain, total = msg
                    self.pages = pages
                    self._set_text(plain)
                    self.progress.config(value=total)
                    self._set_status(f"Done - {total} pages")
                    self.convert_btn.config(state="normal")
                elif kind == "error":
                    self._set_status("Error")
                    self.convert_btn.config(state="normal")
                    messagebox.showerror("Conversion failed", msg[1])
        except queue.Empty:
            pass
        self.root.after(100, self._poll)

    def _set_text(self, content):
        self.text.config(state="normal")
        self.text.delete("1.0", "end")
        self.text.insert("1.0", content)
        self.text.config(state="disabled")

    def _set_status(self, text):
        self.status.config(text=text)

    def copy_all(self):
        content = self.text.get("1.0", "end-1c")
        if not content:
            return
        self.root.clipboard_clear()
        self.root.clipboard_append(content)
        self._set_status("Copied all")

    def copy_selection(self):
        try:
            selection = self.text.get("sel.first", "sel.last")
        except tk.TclError:
            messagebox.showinfo("No selection", "Select some text first.")
            return
        self.root.clipboard_clear()
        self.root.clipboard_append(selection)
        self._set_status("Copied selection")

    def save_as(self):
        if not self.pages:
            messagebox.showinfo("Nothing to save", "Run a conversion first.")
            return
        fmt = self.format_var.get()
        path = filedialog.asksaveasfilename(
            defaultextension=f".{fmt}",
            filetypes=[(f"{fmt.upper()} files", f"*.{fmt}")],
            initialfile=f"extracted.{fmt}",
        )
        if not path:
            return
        try:
            export(self.pages, path, fmt=fmt)
            self._set_status(f"Saved {os.path.basename(path)}")
        except Exception as e:
            messagebox.showerror("Save failed", str(e))


def main():
    setup_logger()
    root = tk.Tk()
    App(root)
    root.mainloop()


if __name__ == "__main__":
    main()
