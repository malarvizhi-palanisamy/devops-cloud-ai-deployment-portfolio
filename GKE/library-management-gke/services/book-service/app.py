import logging
from contextlib import asynccontextmanager
from typing import Annotated

from fastapi import Depends, FastAPI, HTTPException, Request
from fastapi.responses import JSONResponse
from pydantic import BaseModel, ConfigDict, Field
from sqlalchemy import select, text
from sqlalchemy.exc import SQLAlchemyError
from sqlalchemy.orm import Session

from database import create_tables, engine, get_db
from models import Book

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


@asynccontextmanager
async def lifespan(app: FastAPI):
    create_tables()
    yield
    engine.dispose()


app = FastAPI(title="Book Service", lifespan=lifespan)
DbSession = Annotated[Session, Depends(get_db)]


class BookCreate(BaseModel):
    title: str = Field(min_length=1, max_length=255)
    author: str = Field(min_length=1, max_length=255)
    available_copies: int = Field(ge=0)


class BookResponse(BookCreate):
    model_config = ConfigDict(from_attributes=True)
    id: int


@app.exception_handler(SQLAlchemyError)
async def database_error(request: Request, exc: SQLAlchemyError):
    logger.exception("Database request failed", exc_info=exc)
    return JSONResponse(status_code=503, content={"detail": "Database unavailable"})


@app.get("/health")
def health(db: DbSession):
    db.execute(text("SELECT 1"))
    return {"status": "ok"}


@app.get("/books", response_model=list[BookResponse])
def list_books(db: DbSession):
    return db.scalars(select(Book).order_by(Book.id)).all()


@app.get("/books/{book_id}", response_model=BookResponse)
def get_book(book_id: int, db: DbSession):
    book = db.get(Book, book_id)
    if book is None:
        raise HTTPException(status_code=404, detail="Book not found")
    return book


@app.post("/books", response_model=BookResponse, status_code=201)
def create_book(data: BookCreate, db: DbSession):
    book = Book(**data.model_dump())
    db.add(book)
    db.commit()
    logger.info("Created book %s", book.id)
    return book
