from sqlalchemy.orm import Session
from sqlalchemy.exc import SQLAlchemyError

from src.models.document import Document
from src.exceptions.exceptions import RepositoryError
from src.utils.logger import logger


def create_documents(rows: list[dict], db: Session):
    try:
        docs = [Document(**r) for r in rows]
        db.add_all(docs)
        db.commit()
        return docs
    except SQLAlchemyError as exc:
        db.rollback()
        logger.exception("DB error saving documents")
        raise RepositoryError("Unable to save attachments") from exc


def get_documents_for_ticket(ticket_id: int, db: Session):
    try:
        return db.query(Document).filter(Document.ticket_id == ticket_id).order_by(Document.id).all()
    except SQLAlchemyError as exc:
        logger.exception("DB error listing documents for ticket_id=%s", ticket_id)
        raise RepositoryError("Unable to load attachments") from exc


def get_document(doc_id: int, db: Session):
    try:
        return db.query(Document).filter(Document.id == doc_id).first()
    except SQLAlchemyError as exc:
        logger.exception("DB error loading document_id=%s", doc_id)
        raise RepositoryError("Unable to load attachment") from exc