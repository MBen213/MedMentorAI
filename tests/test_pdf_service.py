import fitz

from backend.app.services.pdf_service import extract_pdf_pages


def test_extract_pdf_pages_returns_text_in_page_order(tmp_path):
    pdf_path = tmp_path / "sample.pdf"

    document = fitz.open()

    page1 = document.new_page()
    page1.insert_text((72, 72), "Cardiac electrophysiology")

    page2 = document.new_page()
    page2.insert_text((72, 72), "Action potential")

    document.save(pdf_path)
    document.close()

    pages = extract_pdf_pages(str(pdf_path))

    assert len(pages) == 2
    assert pages[0]["page"] == 1
    assert "Cardiac electrophysiology" in pages[0]["text"]
    assert pages[1]["page"] == 2
    assert "Action potential" in pages[1]["text"]


def test_extract_pdf_pages_ignores_empty_pages(tmp_path):
    pdf_path = tmp_path / "empty_page.pdf"

    document = fitz.open()

    document.new_page()
    page2 = document.new_page()
    page2.insert_text((72, 72), "Medical lecture")

    document.save(pdf_path)
    document.close()

    pages = extract_pdf_pages(str(pdf_path))

    assert len(pages) == 1
    assert pages[0]["page"] == 2
    assert "Medical lecture" in pages[0]["text"]
