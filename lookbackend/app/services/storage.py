import uuid
from pathlib import Path

from fastapi import HTTPException, UploadFile, status

from app.core.config import settings

MAX_UPLOAD_SIZE_BYTES = settings.MAX_UPLOAD_SIZE_MB * 1024 * 1024


def validate_upload(file: UploadFile, size_bytes: int) -> None:
    if file.content_type not in settings.allowed_upload_mime_types_list:
        raise HTTPException(
            status_code=status.HTTP_415_UNSUPPORTED_MEDIA_TYPE,
            detail=f"Unsupported file type: {file.content_type}",
        )
    if size_bytes > MAX_UPLOAD_SIZE_BYTES:
        raise HTTPException(
            status_code=status.HTTP_413_REQUEST_ENTITY_TOO_LARGE,
            detail=f"File exceeds the {settings.MAX_UPLOAD_SIZE_MB}MB limit",
        )


def scan_for_viruses(content: bytes) -> bool:
    """Virus-scan abstraction. No scanner is wired up yet, so this always
    reports clean; swap in a real client (e.g. ClamAV) behind this signature
    without touching callers."""
    return True


def save_homework_file(homework_id: uuid.UUID, upload_file: UploadFile, content: bytes) -> str:
    homework_dir = Path(settings.UPLOAD_DIR) / "homework" / str(homework_id)
    homework_dir.mkdir(parents=True, exist_ok=True)

    extension = Path(upload_file.filename or "").suffix
    file_path = homework_dir / f"{uuid.uuid4()}{extension}"
    file_path.write_bytes(content)
    return str(file_path)
