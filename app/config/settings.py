from pydantic import BaseModel


class Settings(BaseModel):

    worker_count: int = 3

    queue_size: int = 100

    semaphore_limit: int = 2

    max_retries: int = 3

    monitor_interval: int = 5


settings = Settings()