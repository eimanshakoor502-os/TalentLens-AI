import fitz  # PyMuPDF


def extract_pdf_text(file):
    data = file.read()

    try:
        document = fitz.open(stream=data, filetype="pdf")
    except Exception:
        raise ValueError("Invalid or corrupted PDF file")

    text = ""
    for page in document:
        text += page.get_text()
    document.close()

    if not text.strip():
        raise ValueError(
            "No readable text found in PDF. Scanned PDFs need OCR."
        )

    return text