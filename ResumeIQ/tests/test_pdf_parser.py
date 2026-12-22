import pytest
pytest.importorskip("pypdf")
pytest.importorskip("reportlab")
from io import BytesIO
from reportlab.pdfgen import canvas
from utils.pdf_parser import extract_pdf_text, PDFProcessingError

def make_pdf(text="Resume sample with enough content for extraction. Python SQL FastAPI project experience."):
    stream = BytesIO()
    pdf = canvas.Canvas(stream)
    pdf.drawString(72, 720, text)
    pdf.save()
    return stream.getvalue()

def test_valid_pdf_text_extraction():
    text = extract_pdf_text(make_pdf())
    assert "Resume sample" in text
    assert "Python" in text

def test_empty_or_invalid_pdf():
    with pytest.raises(PDFProcessingError):
        extract_pdf_text(b"")
    with pytest.raises(PDFProcessingError):
        extract_pdf_text(b"not a pdf")

def test_pdf_with_too_little_text():
    with pytest.raises(PDFProcessingError):
        extract_pdf_text(make_pdf("tiny"))
