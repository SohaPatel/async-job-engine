from unittest import result

from sqlalchemy import select

from app.core import logger
from app.db.database import AsyncSessionLocal
from app.db.models import DeadLetterJobORM, JobORM
from sqlalchemy import select

from app.db.database import AsyncSessionLocal
from app.db.models import JobORM
from app.models.job import JobStatus
from app.models.job import Job

from datetime import datetime

async def save_job(job):

    print(f"[DB] save_job called for: {job.id}")

    async with AsyncSessionLocal() as session:

        try:

            db_job = JobORM(
                id=job.id,
                job_type=job.job_type,
                payload=job.payload,
                status=job.status.value,
                retries=job.retries,
                max_retries=job.max_retries
            )

            print(f"[DB] Adding job: {job.id}")

            session.add(db_job)

            print(f"[DB] Committing job: {job.id}")

            await session.commit()

            print(f"[DB] Job committed successfully")

        except Exception as e:

            print(f"[DB ERROR] {str(e)}")
from sqlalchemy import select

from app.db.database import AsyncSessionLocal
from app.db.models import JobORM


async def update_job_status(job_id, status):

    print(f"[DB] Updating job {job_id} -> {status.value}")

    async with AsyncSessionLocal() as session:

        try:

            result = await session.execute(
                select(JobORM).where(JobORM.id == job_id)
            )

            db_job = result.scalar_one_or_none()

            if db_job:

                db_job.status = status.value

                await session.commit()

                print(
                    f"[DB] Job {job_id} updated successfully"
                )

            else:

                print(
                    f"[DB] Job not found: {job_id}"
                )

        except Exception as e:

            print(
                f"[DB ERROR] Failed to update job: {str(e)}"
            )

async def mark_job_started(job_id):

    async with AsyncSessionLocal() as session:

        result = await session.execute(
            select(JobORM).where(JobORM.id == job_id)
        )

        db_job = result.scalar_one_or_none()

        if db_job:

            db_job.started_at = datetime.utcnow()

            await session.commit()

async def mark_job_completed(job_id):

    async with AsyncSessionLocal() as session:

        result = await session.execute(
            select(JobORM).where(JobORM.id == job_id)
        )

        db_job = result.scalar_one_or_none()

        if db_job:

            db_job.completed_at = datetime.utcnow()

            await session.commit()

async def get_recoverable_jobs():

    async with AsyncSessionLocal() as session:

        result = await session.execute(
    select(JobORM)
    .where(
        JobORM.status.in_(
            [
                JobStatus.PENDING.value,
                JobStatus.PROCESSING.value
            ]
        )
    )
    .limit(50)
)

        rows = result.scalars().all()

        recovered_jobs = []

        for row in rows:

            recovered_jobs.append(
                Job(
                    id=row.id,
                    job_type=row.job_type,
                    payload=row.payload,
                    status=JobStatus.PENDING,
                    retries=row.retries,
                    max_retries=row.max_retries
                )
            )

        return recovered_jobs

async def move_to_dead_letter_queue(
    job,
    error_message
):

    async with AsyncSessionLocal() as session:

        dlq_job = DeadLetterJobORM(
            id=job.id,
            job_type=job.job_type,
            payload=job.payload,
            error=error_message
        )
        logger.info(
            f"Moving job to dead letter queue: {job.id}"
        )

        session.add(dlq_job)

        await session.commit()

async def get_completed_jobs():

    async with AsyncSessionLocal() as session:

        result = await session.execute(
            select(JobORM)
            .where(JobORM.status == "completed")
        )

        return result.scalars().all()
    
async def get_average_job_duration():

    jobs = await get_completed_jobs()

    durations = []

    for job in jobs:

        if job.started_at and job.completed_at:

            duration = (
                job.completed_at -
                job.started_at
            ).total_seconds()

            durations.append(duration)

    if not durations:
        return 0

    return sum(durations) / len(durations)

async def get_all_jobs(
    limit: int = 20,
    offset: int = 0
):

    async with AsyncSessionLocal() as session:

        result = await session.execute(
            select(JobORM)
            .limit(limit)
            .offset(offset)
        )

        return result.scalars().all()
    
async def get_job_by_id(job_id: str):

    async with AsyncSessionLocal() as session:

        result = await session.execute(
            select(JobORM).where(
                JobORM.id == job_id
            )
        )

        return result.scalar_one_or_none()
    
async def get_dead_letter_jobs():

    async with AsyncSessionLocal() as session:

        result = await session.execute(
            select(DeadLetterJobORM)
        )

        return result.scalars().all()