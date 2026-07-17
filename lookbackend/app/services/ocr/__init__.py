from app.core.config import settings
from app.services.ocr.base import OCRProvider


def get_ocr_provider() -> OCRProvider:
    if settings.OCR_PROVIDER == "tesseract":
        from app.services.ocr.tesseract_provider import TesseractOCRProvider

        return TesseractOCRProvider()
    raise ValueError(f"Unknown OCR_PROVIDER: {settings.OCR_PROVIDER}")


__all__ = ["OCRProvider", "get_ocr_provider"]
