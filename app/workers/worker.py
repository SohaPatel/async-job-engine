import asyncio

from datetime import datetime

from app.core.logger import logger
from app.core.metrics import metrics
from app.core import shutdown

from app.core.worker_registry import (
    worker_heartbeats
)

from app.models.job import JobStatus

from app.processors.processor import process_job

from app.db.repository import (
    update_job_status,
    mark_job_started,
    mark_job_completed,
    move_to_dead_letter_queue
)


class Worker:

    def __init__(self, name, queue, semaphore):

        self.name = name
        self.queue = queue
        self.semaphore = semaphore

    async def run(self):

        logger.info(
            f"{self.name} started"
        )

        while not shutdown.shutdown_requested:

            try:

                # Heartbeat updates every loop iteration
                worker_heartbeats[self.name] = datetime.utcnow()

                logger.info(
                    f"{self.name} waiting for job..."
                )

                job = await self.queue.dequeue()

                logger.info(
                    f"{self.name} DEQUEUE COMPLETE"
                )

                worker_heartbeats[self.name] = datetime.utcnow()

                logger.info(
                    f"{self.name} picked job: {job.id}"
                )

                job.status = JobStatus.PROCESSING

                await update_job_status(
                    job.id,
                    JobStatus.PROCESSING
                )

                logger.info(
                    f"{self.name} STATUS UPDATED"
                )

                await mark_job_started(
                    job.id
                )

                logger.info(
                    f"{self.name} STARTED MARKED"
                )

                async with self.semaphore:

                    logger.info(
                        f"{self.name} ENTERED SEMAPHORE"
                    )

                    metrics.active_jobs += 1

                    try:

                        success = await process_job(job)

                    finally:

                        metrics.active_jobs -= 1

            
                if success:

                    logger.info(
                        f"{self.name} JOB SUCCESS"
                    )

                    job.status = JobStatus.COMPLETED

                    await update_job_status(
                        job.id,
                        JobStatus.COMPLETED
                    )

                    await mark_job_completed(
                        job.id
                    )

                    metrics.completed_jobs += 1

                    logger.info(
                        f"Job completed: {job.id}"
                    )

                else:

                    logger.warning(
                        f"{self.name} JOB FAILED"
                    )

                    job.retries += 1

                    if job.retries < job.max_retries:

                        metrics.retried_jobs += 1

                        logger.warning(
                            f"Retrying job"
                            f"({job.retries}/{job.max_retries}) "
                            f"for job: {job.id}"
                        )

                        job.status = JobStatus.PENDING

                        await update_job_status(
                            job.id,
                            JobStatus.PENDING
                        )

                        logger.warning(
                            f"{self.name} ATTEMPTING RETRY ENQUEUE"
                        )

                        await self.queue.enqueue(
                            job
                        )

                        logger.warning(
                            f"{self.name} RETRY ENQUEUE COMPLETE"
                        )

                    else:

                        logger.error(
                            f"Job permanently failed: {job.id}"
                        )

                        job.status = JobStatus.FAILED

                        await update_job_status(
                            job.id,
                            JobStatus.FAILED
                        )

                        await move_to_dead_letter_queue(
                            job,
                            "Maximum retries exceeded"
                        )

                        metrics.failed_jobs += 1

                        logger.error(
                            f"{job.id} moved to DLQ"
                        )

            except asyncio.CancelledError:

                logger.info(
                    f"{self.name} shutting down cleanly"
                )

                break

            except Exception as e:

                logger.exception(
                    f"{self.name} crashed: {str(e)}"
                )