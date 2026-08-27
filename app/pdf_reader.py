from pathlib import Path

from pypdf import PdfReader


def get_pdf_page_count(pdf_path: Path) -> int:
    """Return the number of pages in a PDF file."""
    reader = PdfReader(str(pdf_path))
    return len(reader.pages)


def extract_page_text(
    pdf_path: Path,
    page_number: int,
) -> str:
    """Extract text from a one-based PDF page number."""
    reader = PdfReader(str(pdf_path))

    if page_number < 1 or page_number > len(reader.pages):
        raise ValueError(
            f"Page {page_number} is outside the PDF's page range."
        )

    page = reader.pages[page_number - 1]
    return page.extract_text() or ""