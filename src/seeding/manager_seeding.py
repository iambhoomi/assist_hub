from src.db.session import SessionLocal
from src.models.user import User,RoleEnum
from src.utils.config import settings
from src.authentication.auth import hash_password

def seed_manager():
    db = SessionLocal()
    try:
        manager = db.query(User).filter(User.role==RoleEnum.MANAGER).first()
        if not manager:
            new_manager= User(email=settings.MANAGER_MAIL,
                              name = settings.MANAGER_NAME,
                              password =hash_password(settings.MANAGER_PASSWORD),
                              role = RoleEnum.MANAGER
            )
            print(new_manager)
            db.add(new_manager)
            db.commit()
            db.refresh(new_manager)
            print("Manager seeding done successfully!")

        else:
            print("Manager already exists")

    except Exception as e:
        db.rollback()
        print("Error creating manager:", str(e))

    finally:
        db.close()