import uuid
from pathlib import Path
from fastapi import UploadFile

from ..config import get_settings


async def save_upload(file: UploadFile) -> Path:
    settings = get_settings()
    extension = Path(file.filename or "").suffix or ".bin"
    destination = settings.storage_dir / f"{uuid.uuid4().hex}{extension}"
    contents = await file.read()
    destination.write_bytes(contents)
    return destination
