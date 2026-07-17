import uuid

import pytest
from fastapi import HTTPException, UploadFile
from starlette.datastructures import Headers

from app.services import storage


def _upload(content_type: str) -> UploadFile:
    return UploadFile(filename="x.png", file=None, headers=Headers({"content-type": content_type}))


def test_validate_upload_rejects_unsupported_mime_type():
    with pytest.raises(HTTPException) as exc_info:
        storage.validate_upload(_upload("application/x-msdownload"), size_bytes=10)
    assert exc_info.value.status_code == 415


def test_validate_upload_rejects_oversized_file():
    with pytest.raises(HTTPException) as exc_info:
        storage.validate_upload(_upload("image/png"), size_bytes=storage.MAX_UPLOAD_SIZE_BYTES + 1)
    assert exc_info.value.status_code == 413


def test_validate_upload_accepts_valid_file():
    storage.validate_upload(_upload("image/png"), size_bytes=1024)


def test_save_homework_file_writes_to_disk(tmp_path, monkeypatch):
    from app.core.config import settings

    monkeypatch.setattr(settings, "UPLOAD_DIR", str(tmp_path))
    upload = _upload("image/png")
    homework_id = uuid.uuid4()
    path = storage.save_homework_file(homework_id, upload, b"hello")
    assert (tmp_path / "homework" / str(homework_id)).exists()
    from pathlib import Path

    assert Path(path).read_bytes() == b"hello"
