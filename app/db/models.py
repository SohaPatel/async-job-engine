from sqlalchemy import (
    Column,
    String,
    Integer,
    JSON,
    DateTime
)

from datetime import datetime

from app.db.database import Base


class JobORM(Base):

    __tablename__ = "jobs"

    id = Column(
        String,
        primary_key=True
    )

    job_type = Column(
        String,
        nullable=False
    )

    payload = Column(
        JSON,
        nullable=False
    )

    status = Column(
        String,
        nullable=False
    )

    retries = Column(
        Integer,
        default=0
    )

    max_retries = Column(
        Integer,
        default=3
    )

    created_at = Column(DateTime, default=datetime.utcnow)
    started_at = Column(DateTime, nullable=True)
    completed_at = Column(DateTime, nullable=True)

class DeadLetterJobORM(Base):

    __tablename__ = "dead_letter_jobs"

    id = Column(
        String,
        primary_key=True
    )

    job_type = Column(
        String,
        nullable=False
    )

    payload = Column(
        JSON,
        nullable=False
    )

    error = Column(
        String,
        nullable=False
    )

    failed_at = Column(
        DateTime,
        default=datetime.utcnow
    )