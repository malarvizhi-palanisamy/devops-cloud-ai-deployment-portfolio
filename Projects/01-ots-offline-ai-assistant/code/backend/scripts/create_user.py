from backend.db.database import SessionLocal
from backend.models.user import User
from backend.core.security import hash_password
from getpass import getpass


db = SessionLocal()


existing_user = (
    db.query(User)
    .filter(
        User.username == "user"
    )
    .first()
)


if existing_user:

    print("Normal user already exists")

else:

    user = User(
        username="user",
        email="user@ots.com",
        hashed_password=hash_password(getpass("Enter user password: ")),
        role="user",
        is_active=True
    )

    db.add(user)
    db.commit()

    print("Normal user created successfully")


db.close()
