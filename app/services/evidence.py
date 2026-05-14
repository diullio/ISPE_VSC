from __future__ import annotations

from pathlib import Path
from uuid import uuid4

from flask import current_app
from werkzeug.datastructures import FileStorage
from werkzeug.utils import secure_filename


def allowed_evidence_file(filename: str) -> bool:
    if "." not in filename:
        return False
    extension = filename.rsplit(".", 1)[1].lower()
    return extension in current_app.config["ALLOWED_EVIDENCE_EXTENSIONS"]


def store_evidence_file(uploaded_file: FileStorage) -> tuple[str, int]:
    original_name = secure_filename(uploaded_file.filename or "evidence")
    extension = Path(original_name).suffix.lower()
    stored_name = f"{uuid4().hex}{extension}"
    destination = Path(current_app.config["UPLOAD_DIR"]) / stored_name
    uploaded_file.save(destination)
    file_size = destination.stat().st_size
    return stored_name, file_size


def evidence_path(stored_filename: str) -> Path:
    return Path(current_app.config["UPLOAD_DIR"]) / stored_filename