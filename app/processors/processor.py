import asyncio
import random

from app.models.job import Job, JobStatus
from app.core.logger import logger
from app.exceptions.job_exceptions import (
    RetryableJobError,
    PermanentJobError
)
from app.core.metrics import metrics
from app.queue.dead_letter_queue import dead_letter_jobs


async def process_job(job: Job) -> bool:
    logger.info(
        f"Processing job: {job.id}"
    )

    job.status = JobStatus.PROCESSING
    metrics.active_jobs += 1

    try:
        if job.job_type == "url_fetch":
            await process_url_fetch(job)

        elif job.job_type == "file_process":
            await process_file(job)

        elif job.job_type == "slow_task":
            await process_slow_task(job)

        else:
            raise PermanentJobError(
                f"Unknown job type: {job.job_type}"
            )

        job.status = JobStatus.COMPLETED
        metrics.completed_jobs += 1

        logger.info(
            f"Job completed: {job.id}"
        )
        metrics.completed_jobs += 1
        metrics.active_jobs -= 1

        return True

    except RetryableJobError as e:
        logger.warning(
            f"Retryable failure: {str(e)}"
        )
        metrics.retried_jobs += 1
        metrics.active_jobs -= 1

        job.retries += 1

        if job.retries >= job.max_retries:
            job.status = JobStatus.FAILED

            dead_letter_jobs.append(job)

            logger.error(
                f"Job permanently failed: {job.id}"
            )

        else:
            logger.info(
                f"Retrying job ({job.retries}/{job.max_retries})"
            )

            job.status = JobStatus.PENDING

        return False

    except PermanentJobError as e:
        logger.error(
            f"Permanent failure: {str(e)}"
        )

        job.status = JobStatus.FAILED
        metrics.failed_jobs += 1
        metrics.active_jobs -= 1

        return False

    except asyncio.CancelledError:
        logger.warning(
            f"Job cancelled due to timeout: {job.id}"
        )

        job.status = JobStatus.FAILED

        raise

    except Exception as e:
        logger.exception(
            f"Unexpected error while processing job: {str(e)}"
        )
        metrics.failed_jobs += 1
        metrics.active_jobs -= 1

        job.status = JobStatus.FAILED

        return False


async def process_url_fetch(job: Job):
    url = job.payload["url"]

    logger.info(
        f"Fetching URL: {url}"
    )

    await asyncio.sleep(2)

    if random.choice([True, False]):
        raise RetryableJobError(
            "Temporary network timeout"
        )

    logger.info(
        "Fetch complete"
    )


async def process_file(job: Job):
    filename = job.payload["filename"]

    logger.info(
        f"Processing file: {filename}"
    )

    await asyncio.sleep(1)

    logger.info(
        "File processing complete"
    )


async def process_slow_task(job: Job):
    logger.info(
        f"Starting slow task: {job.id}"
    )

    await asyncio.sleep(10)

    logger.info(
        "Slow task completed"
    )
    