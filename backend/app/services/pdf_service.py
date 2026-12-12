import fitz


def extract_pdf_pages(file_path: str) -> list[dict]:
    pages = []

    with fitz.open(file_path) as document:
        for index, page in enumerate(document):
            text = page.get_text("text").strip()

            if text:
                pages.append({
                    "page": index + 1,
                    "text": text
                })

    return pages
