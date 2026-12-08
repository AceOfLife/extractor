import uuid
import traceback

from fastapi import FastAPI, BackgroundTasks, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel

from scraper import run_scrape

app = FastAPI()

app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:5173"],
    allow_methods=["*"],
    allow_headers=["*"],
)

# job_id -> {"status": ..., "emails": [...], "query": ...}
JOBS: dict = {}


class SearchRequest(BaseModel):
    query: str


class JobResponse(BaseModel):
    job_id: str
    status: str
    emails: list[str] = []
    error: str = ""


async def _run_job(job_id: str, query: str):
    JOBS[job_id]["status"] = "running"
    try:
        emails = await run_scrape(query)
        JOBS[job_id]["status"] = "completed"
        JOBS[job_id]["emails"] = emails
    except Exception as exc:
        traceback.print_exc()
        JOBS[job_id]["status"] = "failed"
        JOBS[job_id]["error"] = str(exc)


@app.get("/health")
async def health():
    return {"ok": True}


@app.post("/search", response_model=JobResponse)
async def start_search(req: SearchRequest, bg: BackgroundTasks):
    job_id = str(uuid.uuid4())
    JOBS[job_id] = {"status": "pending", "emails": [], "query": req.query}
    bg.add_task(_run_job, job_id, req.query)
    return JobResponse(job_id=job_id, status="pending")


@app.get("/jobs/{job_id}", response_model=JobResponse)
async def get_job(job_id: str):
    job = JOBS.get(job_id)
    if not job:
        raise HTTPException(404, "job not found")
    return JobResponse(
        job_id=job_id,
        status=job["status"],
        emails=job.get("emails", []),
        error=job.get("error", ""),
    )