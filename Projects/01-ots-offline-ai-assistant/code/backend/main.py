
from contextlib import asynccontextmanager

from fastapi import FastAPI

from backend.db.database import Base, engine

# Load models
from backend.models.user import User
from backend.models.document import Document

from backend.config import settings

from backend.api import auth
from backend.api import chat
from backend.api import documents
from backend.api import admin

from vector_db.qdrant import initialize_qdrant


# Initialize PostgreSQL tables
Base.metadata.create_all(bind=engine)


@asynccontextmanager
async def lifespan(app: FastAPI):
    """Initialize required services during application startup."""

    print("[STARTUP] Initializing Qdrant...")

    initialize_qdrant()

    print("[STARTUP] Qdrant initialization completed.")

    yield


app = FastAPI(
    title=settings.PROJECT_NAME,
    lifespan=lifespan,
)


# Register API routers
app.include_router(auth.router)

app.include_router(chat.router)

app.include_router(
    documents.router,
    prefix="/documents",
    tags=["Documents"],
)

app.include_router(admin.router)


@app.get("/")
def home():
    return {
        "message": "OTS AI Assistant Running"
    }
