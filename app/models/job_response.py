from pydantic import BaseModel


class JobResponse(BaseModel):

    id: str
    job_type: str
    status: str
    retries: int
    max_retries: int