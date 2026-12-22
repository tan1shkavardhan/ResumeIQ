from io import BytesIO
from pypdf import PdfReader
from pypdf.errors import PdfReadError
from config import MAX_PDF_BYTES, MAX_RESUME_CHARS

class PDFProcessingError(ValueError):
    """Raised when a resume PDF cannot be safely processed."""

def extract_pdf_text(pdf_bytes: bytes) -> str:
    if not isinstance(pdf_bytes, (bytes, bytearray)) or not pdf_bytes:
        raise PDFProcessingError("The uploaded file is empty or invalid.")
    if len(pdf_bytes) > MAX_PDF_BYTES:
        raise PDFProcessingError("The PDF exceeds the 5 MB limit.")
    if not bytes(pdf_bytes).lstrip().startswith(b"%PDF"):
        raise PDFProcessingError("The uploaded file is not a valid PDF.")
    try:
        reader = PdfReader(BytesIO(pdf_bytes), strict=False)
        if reader.is_encrypted:
            try:
                if reader.decrypt("") == 0:
                    raise PDFProcessingError("This PDF is encrypted and requires a password. Upload an unlocked PDF.")
            except PDFProcessingError:
                raise
            except Exception as exc:
                raise PDFProcessingError("This PDF is encrypted and could not be opened.") from exc
        pages = []
        for page in reader.pages:
            pages.append(page.extract_text() or "")
        text = "\n".join(pages).strip()
    except PDFProcessingError:
        raise
    except Exception as exc:
        raise PDFProcessingError("The PDF could not be read. It may be damaged or password-protected.") from exc
    if len(text) < 40:
        raise PDFProcessingError("Very little text could be extracted. If this is a scanned PDF, OCR is required and is not included in this version.")
    return text[:MAX_RESUME_CHARS]
