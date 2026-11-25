from src.db.session import SessionLocal
from src.models.user import User, RoleEnum
from src.utils.config import settings
from src.authentication.auth import hash_password
from src.utils.logger import logger


def seed_manager():
    db = SessionLocal()
    try:
        if db.query(User).filter(User.role == RoleEnum.MANAGER).first():
            logger.info("Manager already exists")
            return

        password = settings.MANAGER_PASSWORD
        if hasattr(password, "get_secret_value"):
            password = password.get_secret_value()

        manager = User(
            name=settings.MANAGER_NAME.strip(),
            email=settings.MANAGER_MAIL.strip().lower(),  # login lowercases the email
            password=hash_password(password),
            role=RoleEnum.MANAGER,
        )
        db.add(manager)
        db.commit()
        logger.info("Manager seeded: id=%s", manager.id)
    except Exception:
        db.rollback()
        logger.exception("Manager seeding failed")
    finally:
        db.close()