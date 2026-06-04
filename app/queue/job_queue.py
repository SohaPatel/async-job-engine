import asyncio

from app.models.job import Job
from app.core.logger import logger


class JobQueue:

    def __init__(self, maxsize: int = 5):

        self.queue = asyncio.Queue(maxsize=maxsize)

        self.maxsize = maxsize


    async def enqueue(self, job: Job):

        logger.info(
            f"Queue size before enqueue: {self.size()}"
        )

        await self.queue.put(job)

        logger.info(
            f"Enqueued job: {job.id}"
        )

        logger.info(
            f"Queue size after enqueue: {self.size()}"
        )


    async def dequeue(self) -> Job:

        logger.info(
            f"Queue size before dequeue: {self.size()}"
        )

        job = await self.queue.get()

        logger.info(
            f"Dequeued job: {job.id}"
        )

        logger.info(
            f"Queue size after dequeue: {self.queue.qsize()}"
        )

        return job


    def size(self) -> int:
        return self.queue.qsize()


    def is_full(self) -> bool:
        return self.queue.full()


    def is_empty(self) -> bool:
        return self.queue.empty()


# Global shared queue instance
job_queue = JobQueue()