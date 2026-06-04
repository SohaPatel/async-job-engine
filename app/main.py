import asyncio

from app.config.settings import settings
from app.core.metrics import metrics
from app.core.logger import logger

from app.db.database import init_db

from app.queue.job_queue import JobQueue

from app.producers.job_producer import produce_jobs

from app.workers.worker import Worker

from app.db.database import engine
from app.db.models import Base

from app.db.repository import get_average_job_duration, get_recoverable_jobs

from app.core.worker_registry import (
    worker_heartbeats
)
from app.core import shutdown

async def monitor_system(job_queue):

    while True:

        try:

            print("\n============ METRICS ============")
            print(f"Queue Size     : {job_queue.size()}")
            print(f"Active Jobs    : {metrics.active_jobs}")
            print(f"Completed Jobs : {metrics.completed_jobs}")
            print(f"Failed Jobs    : {metrics.failed_jobs}")
            print(f"Retried Jobs   : {metrics.retried_jobs}")
            avg_duration = await get_average_job_duration()
            print(f"Avg Duration  : {avg_duration:.2f}s")
            print("=================================\n")

            print("\nWorker Heartbeats:")
            for worker, timestamp in worker_heartbeats.items():
                print(
        f"{worker}: {timestamp}"
    )

            await asyncio.sleep(5)

        except Exception as e:

            print(f"MONITOR ERROR: {str(e)}")

async def main():

    async with engine.begin() as conn:

        await conn.run_sync(
            Base.metadata.create_all
        )

    logger.info(
        "Database tables initialized"
    )
    await init_db()

    job_queue = JobQueue(
    maxsize=settings.queue_size
)

    semaphore = asyncio.Semaphore(settings.semaphore_limit)

    workers = [

        Worker(
            name=f"Worker-{i+1}",
            queue=job_queue,
            semaphore=semaphore
        )

        for i in range(settings.worker_count)
    ]

    worker_tasks = [

        asyncio.create_task(
            worker.run()
        )

        for worker in workers
    ]

    recovered_jobs = await get_recoverable_jobs()
    for job in recovered_jobs:
        await job_queue.enqueue(job)
    logger.info(
        f"Recovered {len(recovered_jobs)} jobs from database"
            )


    producer_task = asyncio.create_task(
        produce_jobs(job_queue)
    )

    monitor_task = asyncio.create_task(
        monitor_system(job_queue)
    )

    logger.info(
        "Async Job Engine started successfully"
    )

    try:

        # Keeps event loop alive forever
        await asyncio.Event().wait()

    except KeyboardInterrupt:

        logger.info(
            "Shutdown requested"
        )

    finally:
        
        print("\n===== SHUTDOWN INITIATED =====")

    logger.info(
        "Stopping producer and workers..."
    )

    shutdown.shutdown_requested = True

    # Give workers time to finish
    await asyncio.sleep(3)

    producer_task.cancel()
    monitor_task.cancel()

    for task in worker_tasks:
        task.cancel()

    await asyncio.gather(
        producer_task,
        monitor_task,
        *worker_tasks,
        return_exceptions=True
    )

    print("\n===== ENGINE STOPPED =====")


if __name__ == "__main__":

    asyncio.run(main())