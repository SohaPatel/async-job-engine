import asyncio
import random
import uuid

from app.models.job import Job
from app.core.logger import logger
from app.db.repository import save_job
from app.core.shutdown import shutdown_requested

JOB_TYPES = [
    "url_fetch",
    "file_process",
    "slow_task"
]


async def produce_jobs(job_queue):

    counter = 1

    while not shutdown_requested:
        try:
            # Random job type
            job_type = random.choice(JOB_TYPES)

            payload = {}

            if job_type == "url_fetch":
                payload = {
                    "url": "https://example.com"
                }

            elif job_type == "file_process":
                payload = {
                    "filename": f"file_{counter}.csv"
                }

            elif job_type == "slow_task":
                payload = {
                    "duration": 10
                }

            job = Job(
                id=str(uuid.uuid4()),
                job_type=job_type,
                type=job_type,
                payload=payload
            )

            # IMPORTANT
            await save_job(job)
            await job_queue.enqueue(job)

            logger.info(
                f"Produced new job: {job.id}"
            )

            counter += 1

            await asyncio.sleep(1.5)

        except Exception as e:
            logger.exception(
                f"Producer error: {str(e)}"
            )

            await asyncio.sleep(1)