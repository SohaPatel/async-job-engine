from pydantic import BaseModel


class WorkerResponse(BaseModel):

    name: str
    last_heartbeat: str
    status: str