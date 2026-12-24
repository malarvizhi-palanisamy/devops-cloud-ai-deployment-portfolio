import logging
import os
from contextlib import asynccontextmanager
from datetime import datetime, timezone
from typing import Annotated

import httpx
from fastapi import Depends, FastAPI, HTTPException, Request
from fastapi.responses import JSONResponse
from pydantic import BaseModel, ConfigDict, Field
from sqlalchemy import select, text
from sqlalchemy.exc import SQLAlchemyError
from sqlalchemy.orm import Session

from database import create_tables, engine, get_db
from models import Borrow

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)
book_url = os.environ["BOOK_SERVICE_URL"].rstrip("/")
member_url = os.environ["MEMBER_SERVICE_URL"].rstrip("/")


@asynccontextmanager
async def lifespan(app: FastAPI):
    create_tables()
    yield
    engine.dispose()


app = FastAPI(title="Borrow Service", lifespan=lifespan)
DbSession = Annotated[Session, Depends(get_db)]


class BorrowCreate(BaseModel):
    book_id: int = Field(gt=0)
    member_id: int = Field(gt=0)


class ReturnCreate(BaseModel):
    borrow_id: int = Field(gt=0)


class BorrowResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: int
    book_id: int
    member_id: int
    borrow_date: datetime
    return_date: datetime | None
    status: str


@app.exception_handler(SQLAlchemyError)
async def database_error(request: Request, exc: SQLAlchemyError):
    logger.exception("Database request failed", exc_info=exc)
    return JSONResponse(status_code=503, content={"detail": "Database unavailable"})


def verify_exists(url: str, resource: str):
    try:
        response = httpx.get(url, timeout=5.0)
    except httpx.RequestError as exc:
        logger.warning("%s service request failed: %s", resource, exc)
        raise HTTPException(status_code=503, detail=f"{resource} service unavailable") from exc
    if response.status_code == 404:
        raise HTTPException(status_code=404, detail=f"{resource} not found")
    if response.status_code != 200:
        logger.warning("%s service returned HTTP %s", resource, response.status_code)
        raise HTTPException(status_code=503, detail=f"{resource} service unavailable")


@app.get("/health")
def health(db: DbSession):
    db.execute(text("SELECT 1"))
    return {"status": "ok"}


@app.post("/borrow", response_model=BorrowResponse, status_code=201)
def borrow_book(data: BorrowCreate, db: DbSession):
    verify_exists(f"{book_url}/books/{data.book_id}", "Book")
    verify_exists(f"{member_url}/members/{data.member_id}", "Member")

    updated = db.execute(
        text("UPDATE books SET available_copies = available_copies - 1 "
             "WHERE id = :book_id AND available_copies > 0 RETURNING id"),
        {"book_id": data.book_id},
    ).scalar_one_or_none()
    if updated is None:
        raise HTTPException(status_code=409, detail="Book is unavailable")
    record = Borrow(book_id=data.book_id, member_id=data.member_id)
    db.add(record)
    db.commit()
    db.refresh(record)
    logger.info("Created borrowing %s", record.id)
    return record


@app.get("/borrow/{borrow_id}", response_model=BorrowResponse)
def get_borrow(borrow_id: int, db: DbSession):
    record = db.get(Borrow, borrow_id)
    if record is None:
        raise HTTPException(status_code=404, detail="Borrowing not found")
    return record


@app.post("/return", response_model=BorrowResponse)
def return_book(data: ReturnCreate, db: DbSession):
    record = db.scalar(select(Borrow).where(Borrow.id == data.borrow_id).with_for_update())
    if record is None:
        raise HTTPException(status_code=404, detail="Borrowing not found")
    if record.status != "borrowed":
        raise HTTPException(status_code=409, detail="Book already returned")
    updated = db.execute(
        text("UPDATE books SET available_copies = available_copies + 1 "
             "WHERE id = :book_id RETURNING id"),
        {"book_id": record.book_id},
    ).scalar_one_or_none()
    if updated is None:
        raise HTTPException(status_code=409, detail="Book no longer exists")
    record.status = "returned"
    record.return_date = datetime.now(timezone.utc)
    db.commit()
    logger.info("Returned borrowing %s", record.id)
    return record
