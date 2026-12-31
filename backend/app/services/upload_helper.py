from pathlib import Path
import secrets
from fastapi import UploadFile

from backend.app.core.config import get_settings
from backend.app.core.exceptions import AppException


ALLOWED_EXTENSIONS = {
    "avatars": {".png", ".jpg", ".jpeg", ".webp"},
    "documents": {".png", ".jpg", ".jpeg", ".webp", ".pdf"},
    "services": {".png", ".jpg", ".jpeg", ".webp"},
}


async def save_upload_file(file: UploadFile, subfolder: str) -> str:
    """Validate and save an uploaded file locally, returning its public /uploads URL."""
    if subfolder not in ALLOWED_EXTENSIONS:
        raise AppException("Invalid upload target")

    filename = file.filename or ""
    ext = Path(filename).suffix.lower()
    if ext not in ALLOWED_EXTENSIONS[subfolder]:
        allowed = ", ".join(sorted(ALLOWED_EXTENSIONS[subfolder]))
        raise AppException(f"Unsupported file type '{ext}'. Allowed: {allowed}")

    settings = get_settings()
    max_bytes = settings.MAX_UPLOAD_SIZE_MB * 1024 * 1024
    content = await file.read()
    if not content:
        raise AppException("Uploaded file is empty")
    if len(content) > max_bytes:
        raise AppException(f"File exceeds maximum allowed size of {settings.MAX_UPLOAD_SIZE_MB} MB")

    target_dir = settings.upload_path / subfolder
    target_dir.mkdir(parents=True, exist_ok=True)
    safe_name = f"{secrets.token_hex(12)}{ext}"
    (target_dir / safe_name).write_bytes(content)
    return f"/uploads/{subfolder}/{safe_name}"
