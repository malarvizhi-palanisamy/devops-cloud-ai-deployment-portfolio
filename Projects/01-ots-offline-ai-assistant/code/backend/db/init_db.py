from backend.db.database import engine, Base

from backend.models.user import User
from backend.models.document import Document


print("Creating database tables...")


Base.metadata.create_all(
    bind=engine
)


print("Database tables created successfully")
