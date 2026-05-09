from __future__ import annotations

import asyncio
from dataclasses import dataclass, field
from typing import Dict, Optional
from uuid import uuid4

from app.schemas import VerificationJob, VerificationRequest
from app.verification_service import VerificationService


@dataclass
class _JobState:
    job: VerificationJob
    task: Optional[asyncio.Task] = None


class VerificationJobStore:
    def __init__(self):
        self._jobs: Dict[str, _JobState] = {}
        self._service = VerificationService()

    def create_job(self, request: VerificationRequest) -> VerificationJob:
        job_id = str(uuid4())
        job = VerificationJob(job_id=job_id, status="queued", progress=0.0, request=request)
        state = _JobState(job=job)
        self._jobs[job_id] = state
        state.task = asyncio.create_task(self._run(job_id))
        return job

    async def _run(self, job_id: str) -> None:
        state = self._jobs[job_id]
        try:
            state.job.status = "running"
            state.job.progress = 0.2
            result = await self._service.run_sync(state.job.request)
            result.response_mode = "verification_async_job"
            state.job.result = result
            state.job.progress = 1.0
            state.job.status = "completed"
        except Exception as exc:  # noqa: BLE001
            state.job.status = "failed"
            state.job.error = str(exc)
            state.job.progress = 1.0

    def get_job(self, job_id: str) -> Optional[VerificationJob]:
        state = self._jobs.get(job_id)
        return state.job if state else None
