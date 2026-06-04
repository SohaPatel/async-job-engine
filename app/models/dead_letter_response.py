from pydantic import BaseModel


class DeadLetterResponse(BaseModel):

    id: str
    job_type: str
    error: str