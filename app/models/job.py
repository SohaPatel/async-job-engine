from uuid import uuid4
from pydantic import BaseModel, Field
from typing import Dict, Any
from enum import Enum


class JobStatus(str, Enum):
    PENDING = "pending"
    PROCESSING = "processing"
    COMPLETED = "completed"
    FAILED = "failed"
    CANCELLED = "cancelled"


class Job(BaseModel):
    id: str = Field(default_factory=lambda: str(uuid4()))

    job_type: str

    payload: Dict[str, Any]

    status: JobStatus = JobStatus.PENDING

    retries: int = 0

    max_retries: int = 3