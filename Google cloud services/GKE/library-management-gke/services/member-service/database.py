import logging
import os
import time

from sqlalchemy import URL, create_engine, text
from sqlalchemy.exc import OperationalError
from sqlalchemy.orm import DeclarativeBase, sessionmaker

logger = logging.getLogger(__name__)

database_url = URL.create(
    "postgresql+psycopg",
    username=os.environ["DB_USER"],
    password=os.environ["DB_PASSWORD"],
    host=os.environ["DB_HOST"],
    port=int(os.getenv("DB_PORT", "5432")),
    database=os.environ["DB_NAME"],
)
engine = create_engine(database_url, pool_pre_ping=True, connect_args={"connect_timeout": 5})
SessionLocal = sessionmaker(bind=engine, expire_on_commit=False)


class Base(DeclarativeBase):
    pass


def create_tables():
    for attempt in range(1, 16):
        try:
            with engine.begin() as connection:
                # Serialize create_all across services and concurrent replicas.
                connection.execute(text("SELECT pg_advisory_xact_lock(742031)"))
                Base.metadata.create_all(connection)
            logger.info("Database tables are ready")
            return
        except OperationalError:
            logger.warning("Database unavailable (attempt %s/15)", attempt)
            if attempt == 15:
                raise
            time.sleep(2)


def get_db():
    with SessionLocal() as session:
        yield session
