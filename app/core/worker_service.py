from datetime import datetime

from app.core.worker_registry import (
    worker_heartbeats
)


def get_worker_statuses():

    workers = []

    now = datetime.utcnow()

    for name, heartbeat in worker_heartbeats.items():

        seconds = (
            now - heartbeat
        ).total_seconds()

        status = (
            "alive"
            if seconds < 15
            else "stale"
        )

        workers.append(
            {
                "name": name,
                "last_heartbeat": str(heartbeat),
                "status": status
            }
        )

    return workers