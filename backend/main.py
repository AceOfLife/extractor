import json
import traceback
import uuid
from contextlib import asynccontextmanager

from fastapi import FastAPI, BackgroundTasks, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel

from db import Base, Job, Session, engine
from scraper import run_scrape
from names import make_name_query


@asynccontextmanager
async def lifespan(app: FastAPI):
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)
    yield


app = FastAPI(lifespan=lifespan)

app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        "http://localhost:5173",
        "https://extractor-seven-blush.vercel.app",  # replace with your real Vercel URL
    ],
    allow_methods=["*"],
    allow_headers=["*"],
)


class SearchRequest(BaseModel):
    query: str


class JobResponse(BaseModel):
    job_id: str
    status: str
    emails: list[str] = []
    error: str = ""


async def _run_job(job_id: str, query: str):
    async with Session() as session:
        job = await session.get(Job, job_id)
        if job:
            job.status = "running"
            await session.commit()

    try:
        emails = await run_scrape(query)
        async with Session() as session:
            job = await session.get(Job, job_id)
            if job:
                job.status = "completed"
                job.emails = json.dumps(emails)
                await session.commit()
    except Exception as exc:
        traceback.print_exc()
        async with Session() as session:
            job = await session.get(Job, job_id)
            if job:
                job.status = "failed"
                job.error = str(exc)
                await session.commit()


class NameQueryRequest(BaseModel):
    region: str = "usa"


@app.post("/name-query")
async def name_query(req: NameQueryRequest):
    return make_name_query(req.region)


@app.get("/health")
async def health():
    return {"ok": True}


@app.post("/search", response_model=JobResponse)
async def start_search(req: SearchRequest, bg: BackgroundTasks):
    job_id = str(uuid.uuid4())
    async with Session() as session:
        session.add(Job(id=job_id, query=req.query, status="pending", emails="[]", error=""))
        await session.commit()
    bg.add_task(_run_job, job_id, req.query)
    return JobResponse(job_id=job_id, status="pending")


@app.get("/jobs/{job_id}", response_model=JobResponse)
async def get_job(job_id: str):
    async with Session() as session:
        job = await session.get(Job, job_id)
        if not job:
            raise HTTPException(404, "job not found")
    try:
        emails = json.loads(job.emails)
        if not isinstance(emails, list):
            emails = []
    except Exception:
        emails = []
    return JobResponse(job_id=job.id, status=job.status, emails=emails, error=job.error)