import asyncio


class Metrics:

    def __init__(self):

        self.completed_jobs = 0
        self.failed_jobs = 0
        self.retried_jobs = 0
        self.active_jobs = 0


metrics = Metrics()