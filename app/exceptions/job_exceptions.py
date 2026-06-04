class JobError(Exception):
    """Base exception for all job-related errors."""


class RetryableJobError(JobError):
    """Errors that should trigger retries."""


class PermanentJobError(JobError):
    """Errors that should NOT retry."""