import os
from collections.abc import Generator

from sqlalchemy import URL, create_engine
from sqlalchemy.orm import DeclarativeBase, Session, sessionmaker


class Base(DeclarativeBase):
    pass


def _create_database_url() -> URL | str:
    database_url = os.getenv("DATABASE_URL")
    if database_url:
        return database_url

    return URL.create(
        "postgresql+psycopg2",
        username=os.getenv("INCIDENT_DB_USER", "incident_api"),
        password=os.getenv("INCIDENT_DB_PASSWORD", ""),
        host=os.getenv("INCIDENT_DB_HOST", "localhost"),
        port=int(os.getenv("INCIDENT_DB_PORT", "5432")),
        database=os.getenv("INCIDENT_DB_NAME", "incident_manager"),
    )


engine = create_engine(_create_database_url(), pool_pre_ping=True)
SessionLocal = sessionmaker(bind=engine, autoflush=False, autocommit=False)


def get_db() -> Generator[Session, None, None]:
    if not os.getenv("DATABASE_URL") and not os.getenv("INCIDENT_DB_PASSWORD"):
        raise RuntimeError(
            "Set DATABASE_URL or INCIDENT_DB_PASSWORD to configure the database."
        )

    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()
