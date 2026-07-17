from abc import ABC, abstractmethod


class OCRProvider(ABC):
    """Extracts text from a homework file. Implementations may shell out to a
    local binary (Tesseract), call a library (PaddleOCR), or call a cloud API
    - callers only depend on this interface."""

    @abstractmethod
    def extract_text(self, file_path: str, mime_type: str) -> str: ...
