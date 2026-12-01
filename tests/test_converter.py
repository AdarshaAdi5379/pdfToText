from src.converter import ocr_pdf


def test_ocr_pdf_returns_every_page(sample_pdf):
    results, total = ocr_pdf(sample_pdf, dpi=72, lang="eng", workers=2)
    assert total == 3
    assert {n for n, _ in results} == {1, 2, 3}


def test_ocr_pdf_reports_progress(sample_pdf):
    seen = []
    ocr_pdf(
        sample_pdf,
        dpi=72,
        lang="eng",
        workers=2,
        progress_callback=lambda done, total: seen.append((done, total)),
    )
    assert seen[-1] == (3, 3)
    assert [d for d, _ in seen] == [1, 2, 3]
