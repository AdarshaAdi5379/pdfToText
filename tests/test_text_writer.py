from src.text_writer import write_full_output


def test_writes_marker_for_every_page_with_failed_placeholder(tmp_path):
    out = tmp_path / "out.txt"
    results = [(1, "alpha\n"), (3, "gamma\n")]

    write_full_output(results, str(out), total_pages=3)

    text = out.read_text(encoding="utf-8")
    assert "===== PAGE 1 =====" in text
    assert "alpha" in text
    assert "===== PAGE 2 =====" in text
    assert "===== PAGE 3 =====" in text
    assert "gamma" in text
    assert "[OCR FAILED]" in text
    assert text.index("PAGE 1") < text.index("PAGE 2") < text.index("PAGE 3")
