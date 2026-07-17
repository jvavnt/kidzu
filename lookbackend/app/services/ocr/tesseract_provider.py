from fastapi import HTTPException, status

from app.services.ocr.base import OCRProvider

MIN_PDF_TEXT_LAYER_LENGTH = 40


class TesseractOCRProvider(OCRProvider):
    """OCR via the local `tesseract` binary (through pytesseract). PDFs are
    read directly when they already have a text layer (fast, accurate); if
    not - e.g. a scanned/handwritten page - each page is rasterized and OCR'd
    (imports are lazy so the app still boots without these optional deps)."""

    def extract_text(self, file_path: str, mime_type: str) -> str:
        if mime_type == "application/pdf":
            return self._extract_pdf(file_path)
        return self._extract_image(file_path)

    def _extract_image(self, file_path: str) -> str:
        try:
            import pytesseract
            from PIL import Image
        except ImportError as exc:
            raise HTTPException(
                status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
                detail="OCR dependencies (pytesseract/Pillow) are not installed.",
            ) from exc

        try:
            with Image.open(file_path) as image:
                return pytesseract.image_to_string(image).strip()
        except pytesseract.TesseractNotFoundError as exc:
            raise HTTPException(
                status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
                detail="Tesseract binary not found. Install tesseract-ocr or set OCR_PROVIDER.",
            ) from exc

    def _extract_pdf(self, file_path: str) -> str:
        try:
            import fitz  # PyMuPDF
        except ImportError as exc:
            raise HTTPException(
                status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
                detail="OCR dependency PyMuPDF is not installed.",
            ) from exc

        text_parts: list[str] = []
        with fitz.open(file_path) as doc:
            for page in doc:
                text_parts.append(page.get_text().strip())
        text_layer = "\n".join(part for part in text_parts if part).strip()

        if len(text_layer) >= MIN_PDF_TEXT_LAYER_LENGTH:
            return text_layer

        # Likely scanned/handwritten - rasterize each page and OCR it.
        try:
            import pytesseract
            from PIL import Image
        except ImportError as exc:
            raise HTTPException(
                status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
                detail="OCR dependencies (pytesseract/Pillow) are not installed.",
            ) from exc

        ocr_parts: list[str] = []
        with fitz.open(file_path) as doc:
            for page in doc:
                pixmap = page.get_pixmap(dpi=200)
                image = Image.frombytes("RGB", (pixmap.width, pixmap.height), pixmap.samples)
                try:
                    ocr_parts.append(pytesseract.image_to_string(image).strip())
                except pytesseract.TesseractNotFoundError as exc:
                    raise HTTPException(
                        status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
                        detail="Tesseract binary not found. Install tesseract-ocr or set OCR_PROVIDER.",
                    ) from exc
        return "\n".join(part for part in ocr_parts if part).strip()
