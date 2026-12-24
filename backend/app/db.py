from collections.abc import Generator

import boto3
from sqlalchemy import create_engine, event
from sqlalchemy.orm import DeclarativeBase, Session, sessionmaker

from app.config import settings

engine = create_engine(settings.database_url, pool_pre_ping=True)

if settings.db_iam_auth:
    rds = boto3.client("rds")

    @event.listens_for(engine, "do_connect")
    def add_iam_token(dialect, conn_rec, cargs, cparams):
        # IAM tokens expire after 15 minutes, so make one per new connection
        cparams["password"] = rds.generate_db_auth_token(
            DBHostname=cparams["host"],
            Port=cparams.get("port", 5432),
            DBUsername=cparams["user"],
        )


SessionLocal = sessionmaker(bind=engine, autoflush=False, expire_on_commit=False)


class Base(DeclarativeBase):
    pass


def get_db() -> Generator[Session, None, None]:
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()

 