from pydantic import BaseModel


class MetricsResponse(BaseModel):

    active_jobs: int
    completed_jobs: int
    failed_jobs: int
    retried_jobs: int
    average_duration: float