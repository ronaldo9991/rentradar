from fastapi import FastAPI, Form, HTTPException
from fastapi.middleware.cors import CORSMiddleware

from app.config import get_settings
from app.elastic_client import ElasticClient
from app.hermes_agent import HermesAgent
from app.response_client import ResponseClient
from app.schemas import (
    HealthResponse,
    RentRadarResponse,
    SeedResponse,
    TextAskRequest,
    VerificationJob,
    VerificationJobCreated,
    VerificationRequest,
    VerificationResult,
)
from app.verification_jobs import VerificationJobStore
from app.verification_service import VerificationService

settings = get_settings()
elastic_client = ElasticClient(settings)
response_client = ResponseClient()
agent = HermesAgent(elastic_client=elastic_client, response_client=response_client)
verification_service = VerificationService()
verification_jobs = VerificationJobStore()

app = FastAPI(title=settings.service_name)

app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        settings.frontend_origin,
        "http://localhost:3000",
        "http://127.0.0.1:3000",
        "http://localhost:3010",
        "http://127.0.0.1:3010",
    ],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.get("/health", response_model=HealthResponse)
async def health():
    return {"status": "ok", "service": settings.service_name}


@app.post("/ask-text", response_model=RentRadarResponse)
async def ask_text(payload: TextAskRequest):
    if not payload.message.strip():
        raise HTTPException(status_code=400, detail="message is required")
    return await agent.ask(payload.message)


@app.post("/ask-voice", response_model=RentRadarResponse)
async def ask_voice(transcript: str = Form(...)):
    if not transcript.strip():
        raise HTTPException(status_code=400, detail="transcript is required")
    return await agent.ask(transcript, transcript=transcript)


@app.post("/seed", response_model=SeedResponse)
async def seed():
    return elastic_client.seed()


@app.post("/verify", response_model=VerificationResult)
async def verify(payload: VerificationRequest):
    if payload.mode not in {"sync", "async"}:
        raise HTTPException(status_code=400, detail="mode must be 'sync' or 'async'")
    if payload.mode == "async":
        raise HTTPException(
            status_code=400,
            detail="Use /verify/jobs for async mode creation.",
        )
    return await verification_service.run_sync(payload)


@app.post("/verify/jobs", response_model=VerificationJobCreated)
async def create_verify_job(payload: VerificationRequest):
    request = payload.model_copy(update={"mode": "async"})
    job = verification_jobs.create_job(request)
    return {"job_id": job.job_id, "status": job.status}


@app.get("/verify/jobs/{job_id}", response_model=VerificationJob)
async def get_verify_job(job_id: str):
    job = verification_jobs.get_job(job_id)
    if not job:
        raise HTTPException(status_code=404, detail="job not found")
    return job
