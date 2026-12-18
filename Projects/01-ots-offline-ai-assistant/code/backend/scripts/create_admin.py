from backend.db.database import SessionLocal
from backend.models.user import User
from backend.core.security import hash_password
from getpass import getpass

db = SessionLocal()


existing_user = (
    db.query(User)
    .filter(
        User.username == "admin"
    )
    .first()
)


if existing_user:

    print("Admin user already exists")

else:

    admin = User(
        username="admin",
        email="admin@ots.com",
        hashed_password=hash_password(getpass("Enter admin password: ")),
        role="admin",
        is_active=True
    )

    db.add(admin)
    db.commit()

    print("Admin user created successfully")


db.close()
