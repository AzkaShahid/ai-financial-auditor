import os

from dotenv import load_dotenv

from sqlalchemy import create_engine, URL
from sqlalchemy.orm import (
    DeclarativeBase,
    sessionmaker
)

load_dotenv()


database_url = URL.create(
    drivername="postgresql+psycopg",
    username=os.getenv("DB_USER", "postgres"),
    password=os.getenv("DB_PASSWORD"),
    host=os.getenv("DB_HOST", "localhost"),
    port=int(os.getenv("DB_PORT", "5432")),
    database=os.getenv(
        "DB_NAME",
        "ai_financial_auditor"
    )
)


engine = create_engine(
    database_url,
    pool_pre_ping=True
)


SessionLocal = sessionmaker(
    bind=engine,
    autoflush=False,
    expire_on_commit=False
)


class Base(DeclarativeBase):
    pass


def initialize_database():

    from database import models

    Base.metadata.create_all(bind=engine)