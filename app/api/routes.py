from fastapi import APIRouter

from app.db.repository import get_all_jobs
from app.models.job_response import JobResponse
from app.core.metrics import metrics
from app.models.response import MetricsResponse
from app.db.repository import get_average_job_duration
from fastapi import HTTPException
from fastapi import Query

from app.db.repository import (
    get_job_by_id
)
from app.db.repository import (
    get_dead_letter_jobs
)

from app.models.dead_letter_response import (
    DeadLetterResponse
)

from app.core.worker_service import (
    get_worker_statuses
)

from app.models.worker_response import (
    WorkerResponse
)
router = APIRouter()


@router.get("/health")
async def health():

    return {
        "status": "healthy"
    }

@router.get(
    "/jobs",
    response_model=list[JobResponse]
)
@router.get(
    "/jobs",
    response_model=list[JobResponse]
)
async def get_jobs(

    limit: int = Query(
        default=20,
        ge=1,
        le=100
    ),

    offset: int = Query(
        default=0,
        ge=0
    )
):

    jobs = await get_all_jobs(
        limit=limit,
        offset=offset
    )

    return [
        JobResponse(
            id=job.id,
            job_type=job.job_type,
            status=job.status,
            retries=job.retries,
            max_retries=job.max_retries
        )
        for job in jobs
    ]
@router.get("/")
async def root():

    return {
        "message": "Async Job Engine API"
    }

@router.get(
    "/metrics",
    response_model=MetricsResponse
)
async def get_metrics():

    avg_duration = await get_average_job_duration()

    return MetricsResponse(
        active_jobs=metrics.active_jobs,
        completed_jobs=metrics.completed_jobs,
        failed_jobs=metrics.failed_jobs,
        retried_jobs=metrics.retried_jobs,
        average_duration=avg_duration
    )
@router.get(
    "/jobs/{job_id}",
    response_model=JobResponse
)
async def get_job(job_id: str):

    job = await get_job_by_id(job_id)

    if not job:

        raise HTTPException(
            status_code=404,
            detail="Job not found"
        )

    return JobResponse(
        id=job.id,
        job_type=job.job_type,
        status=job.status,
        retries=job.retries,
        max_retries=job.max_retries
    )

@router.get(
    "/dead-letter-jobs",
    response_model=list[DeadLetterResponse]
)
async def dead_letter_jobs():

    jobs = await get_dead_letter_jobs()

    return [
        DeadLetterResponse(
            id=job.id,
            job_type=job.job_type,
            error=job.error
        )
        for job in jobs
    ]

@router.get(
    "/workers",
    response_model=list[WorkerResponse]
)
async def get_workers():

    workers = get_worker_statuses()

    return [
        WorkerResponse(**worker)
        for worker in workers
    ]