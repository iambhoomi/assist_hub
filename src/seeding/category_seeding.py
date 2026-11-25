from src.db.session import SessionLocal
from src.models.category import Category
from src.utils.logger import logger

DEFAULTS = ["Billing issue", "Delivery issue", "Defective item"]


def seed_categories():
    db = SessionLocal()
    try:
        if db.query(Category).count() == 0:
            db.add_all([Category(name=n) for n in DEFAULTS])
            db.commit()
            logger.info("Default categories added")
    except Exception:
        db.rollback()
        logger.exception("Category seeding failed")
    finally:
        db.close()