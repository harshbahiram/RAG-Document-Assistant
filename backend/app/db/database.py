from fastapi import Depends
from sqlalchemy import create_engine, event, text
from sqlalchemy.orm import declarative_base, sessionmaker, Session
from uuid import UUID

from app.core.config import DATABASE_URL
from app.core.security import get_current_user


engine = create_engine(
    DATABASE_URL,
    pool_pre_ping=True,
    echo=False,
)


class AuthenticatedSession(Session):
    pass


SessionLocal = sessionmaker(
    autocommit=False,
    autoflush=False,
    bind=engine,
    class_=AuthenticatedSession,
)

Base = declarative_base()


@event.listens_for(AuthenticatedSession, "after_begin")
def set_database_user(session, transaction, connection):
    user_id = session.info.get("user_id")

    if user_id is not None:
        connection.execute(
            text("""
                SELECT set_config(
                    'app.current_user_id',
                    :user_id,
                    true
                )
            """),
            {"user_id": str(user_id)},
        )


def get_db():
    db = SessionLocal()

    try:
        yield db
    finally:
        db.close()


def get_authenticated_db(
    user_id: UUID = Depends(get_current_user),
):
    db = SessionLocal()
    db.info["user_id"] = str(user_id)

    try:
        yield db
    except Exception:
        db.rollback()
        raise
    finally:
        db.close()