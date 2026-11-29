from io import BytesIO
from docx import Document
from fpdf import FPDF


_PDF_TRANSLATION = str.maketrans({
    "•": "- ",
    "–": "-",
    "—": "-",
    "‘": "'",
    "’": "'",
    "“": '"',
    "”": '"',
    "…": "...",
    "€": "EUR",
})


def _pdf_compatible_text(value: str) -> str:
    """Keep German Latin-1 characters and replace unsupported typography."""
    translated = value.translate(_PDF_TRANSLATION)
    return "".join(character if ord(character) <= 255 else "?" for character in translated)


def create_pdf_from_text(title: str, body: str) -> bytes:
    """Create a simple A4 PDF using FPDF's built-in Latin-1 font."""
    pdf = FPDF(format="A4")
    pdf.add_page()
    pdf.set_auto_page_break(auto=True, margin=15)
    pdf.set_font("Arial", size=12)
    pdf.multi_cell(0, 6, _pdf_compatible_text(title))
    pdf.ln(4)
    pdf.set_font("Arial", size=11)
    pdf.multi_cell(0, 6, _pdf_compatible_text(body))

    output = pdf.output(dest="S")
    if isinstance(output, str):
        return output.encode("latin-1")
    return bytes(output)


def create_docx_from_text(title: str, body: str) -> bytes:
    """Create a DOCX document with a title and one paragraph per source line."""
    doc = Document()
    doc.add_heading(title, level=1)
    for line in body.splitlines():
        doc.add_paragraph(line)
    output = BytesIO()
    doc.save(output)
    return output.getvalue()
