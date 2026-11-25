"""Attachment checks, upload to S3, and download links."""

import mimetypes
import os
import re
import uuid

from sqlalchemy.orm import Session

from src.repository import document as document_repo
from src.service import s3
from src.exceptions.exceptions import RepositoryError, ServiceError
from src.exceptions.ticket import InvalidAttachment, TicketNotFound
from src.utils.logger import logger

MAX_FILES = 5
MAX_BYTES = 5 * 1024 * 1024
ALLOWED = {"png", "jpg", "jpeg", "gif", "webp", "pdf", "txt", "log", "csv", "json"}
TEXT_TYPES = {"txt", "log", "csv", "json"}


def read_upload(upload) -> dict:
    # read one byte past the limit so oversized files are caught without loading them fully
    return {"filename": upload.filename or "", "data": upload.file.read(MAX_BYTES + 1)}


def _safe_name(name: str) -> str:
    name = os.path.basename(name.replace("\\", "/")).strip()
    name = re.sub(r"[^A-Za-z0-9._ -]", "_", name)
    return name[:100] or "file"


def _ext(name: str) -> str:
    return os.path.splitext(name)[1].lower().lstrip(".")


def _looks_valid(ext: str, data: bytes) -> bool:
    if ext == "png":
        return data.startswith(b"\x89PNG\r\n\x1a\n")
    if ext in ("jpg", "jpeg"):
        return data.startswith(b"\xff\xd8\xff")
    if ext == "gif":
        return data.startswith(b"GIF8")
    if ext == "webp":
        return data[:4] == b"RIFF" and data[8:12] == b"WEBP"
    if ext == "pdf":
        return data.startswith(b"%PDF")
    if ext in TEXT_TYPES:
        return b"\x00" not in data
    return False


def validate_files(files: list[dict]) -> None:
    """Runs before the ticket is created, so a bad file means no ticket."""
    if len(files) > MAX_FILES:
        raise InvalidAttachment(f"You can attach at most {MAX_FILES} files.")
    for f in files:
        name = _safe_name(f["filename"])
        ext = _ext(name)
        if ext not in ALLOWED:
            raise InvalidAttachment(f'"{name}" isn\'t a supported file type. Allowed: {", ".join(sorted(ALLOWED))}.')
        if len(f["data"]) == 0:
            raise InvalidAttachment(f'"{name}" is empty. Please attach a file with content.')
        if len(f["data"]) > MAX_BYTES:
            raise InvalidAttachment(f'"{name}" is larger than {MAX_BYTES // (1024 * 1024)} MB.')
        if not _looks_valid(ext, f["data"]):
            raise InvalidAttachment(f'"{name}" can\'t be read as a valid .{ext} file. Please check it and try again.')


def save_files(ticket_id: int, files: list[dict], db: Session) -> None:
    """Uploads each file to S3 and saves its details (ticket, name, type, size) in the documents table."""
    if not files:
        return
    try:
        rows = []
        for f in files:
            name = _safe_name(f["filename"])
            key = f"tickets/{ticket_id}/{uuid.uuid4().hex}_{name}"
            content_type = mimetypes.guess_type(name)[0] or "application/octet-stream"
            url = s3.upload(key, f["data"], content_type)
            rows.append({"ticket_id": ticket_id, "s3_key": key, "s3_url": url, "filename": name,
                         "content_type": content_type, "size": len(f["data"])})
        document_repo.create_documents(rows, db)
    except (s3.StorageError, RepositoryError) as exc:
        logger.exception("Failed saving attachments for ticket_id=%s", ticket_id)
        raise ServiceError(f"Ticket #{ticket_id} was created, but its attachments couldn't be saved.") from exc


def list_documents(ticket_id: int, db: Session):
    try:
        return document_repo.get_documents_for_ticket(ticket_id, db)
    except RepositoryError as exc:
        raise ServiceError("Unable to load attachments") from exc


def get_document(doc_id: int, db: Session):
    try:
        doc = document_repo.get_document(doc_id, db)
    except RepositoryError as exc:
        raise ServiceError("Unable to load attachment") from exc
    if doc is None:
        raise TicketNotFound("Attachment not found.")
    return doc


def download_url(doc) -> str:
    try:
        return s3.presigned_url(doc.s3_key, doc.filename)
    except s3.StorageError as exc:
        raise ServiceError("Couldn't open this file right now. Please try again.") from exc