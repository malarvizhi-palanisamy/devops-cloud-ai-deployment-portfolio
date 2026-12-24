import logging
from contextlib import asynccontextmanager
from typing import Annotated

from fastapi import Depends, FastAPI, HTTPException, Request
from fastapi.responses import JSONResponse
from pydantic import BaseModel, ConfigDict, Field
from sqlalchemy import select, text
from sqlalchemy.exc import IntegrityError, SQLAlchemyError
from sqlalchemy.orm import Session

from database import create_tables, engine, get_db
from models import Member

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


@asynccontextmanager
async def lifespan(app: FastAPI):
    create_tables()
    yield
    engine.dispose()


app = FastAPI(title="Member Service", lifespan=lifespan)
DbSession = Annotated[Session, Depends(get_db)]


class MemberCreate(BaseModel):
    name: str = Field(min_length=1, max_length=255)
    email: str = Field(min_length=3, max_length=255)


class MemberResponse(MemberCreate):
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


@app.get("/members", response_model=list[MemberResponse])
def list_members(db: DbSession):
    return db.scalars(select(Member).order_by(Member.id)).all()


@app.get("/members/{member_id}", response_model=MemberResponse)
def get_member(member_id: int, db: DbSession):
    member = db.get(Member, member_id)
    if member is None:
        raise HTTPException(status_code=404, detail="Member not found")
    return member


@app.post("/members", response_model=MemberResponse, status_code=201)
def create_member(data: MemberCreate, db: DbSession):
    member = Member(**data.model_dump())
    db.add(member)
    try:
        db.commit()
    except IntegrityError as exc:
        db.rollback()
        if getattr(exc.orig, "sqlstate", None) == "23505":
            raise HTTPException(status_code=409, detail="Email already registered") from exc
        raise
    logger.info("Created member %s", member.id)
    return member
