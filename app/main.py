import asyncio
import os
import uuid
from pathlib import Path
from typing import Dict

from dotenv import load_dotenv
from fastapi import BackgroundTasks, FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import FileResponse

from app.engine import MusicEngine
from app.preprocessing import prepare_arabic_job
from app.schemas import GenerateRequest, JobCreatedResponse, JobStatusResponse

load_dotenv()

app = FastAPI(title="Nagham AI Music Backend", version="0.1.0")

cors_origins = [o.strip() for o in os.getenv("CORS_ORIGINS", "*").split(",") if o.strip()]
app.add_middleware(
    CORSMiddleware,
    allow_origins=cors_origins,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

engine = MusicEngine()
JOBS: Dict[str, dict] = {}
SEMAPHORE = asyncio.Semaphore(int(os.getenv("MAX_CONCURRENT_JOBS", "2")))


@app.get("/health")
async def health():
    return {"status": "ok", "engine_mode": engine.mode, "model_id": engine.model_id}


async def _run_job(job_id: str, req: GenerateRequest, prompt: str, lyrics: str) -> None:
    JOBS[job_id]["status"] = "processing"
    JOBS[job_id]["progress"] = 35
    try:
        async with SEMAPHORE:
            JOBS[job_id]["progress"] = 65
            filename = await asyncio.to_thread(engine.generate, job_id, req, prompt, lyrics)
        JOBS[job_id]["status"] = "completed"
        JOBS[job_id]["progress"] = 100
        JOBS[job_id]["audio_url"] = f"/api/v1/audio/{filename}"
    except Exception as exc:
        JOBS[job_id]["status"] = "failed"
        JOBS[job_id]["progress"] = 100
        JOBS[job_id]["error"] = str(exc)


@app.post("/api/v1/generate", response_model=JobCreatedResponse)
async def create_generation_job(req: GenerateRequest, background_tasks: BackgroundTasks):
    job_id = f"nagham_{uuid.uuid4().hex[:10]}"
    prompt, lyrics = prepare_arabic_job(
        raw_lyrics=req.lyrics,
        user_prompt=req.prompt,
        dialect=req.preprocessing.dialect,
        maqam_scale=req.preprocessing.maqam_scale,
        auto_tashkeel=req.preprocessing.auto_tashkeel,
    )
    JOBS[job_id] = {
        "job_id": job_id,
        "status": "queued",
        "progress": 10,
        "audio_url": None,
        "error": None,
        "engine_mode": engine.mode,
    }
    background_tasks.add_task(_run_job, job_id, req, prompt, lyrics)
    return JobCreatedResponse(
        job_id=job_id,
        status="queued",
        normalized_prompt=prompt,
        normalized_lyrics=lyrics,
    )


@app.get("/api/v1/jobs/{job_id}", response_model=JobStatusResponse)
async def get_job_status(job_id: str):
    job = JOBS.get(job_id)
    if not job:
        raise HTTPException(status_code=404, detail="Job not found")
    return JobStatusResponse(**job)


@app.get("/api/v1/audio/{filename}")
async def get_audio(filename: str):
    safe_name = Path(filename).name
    path = engine.output_dir / safe_name
    if not path.exists():
        raise HTTPException(status_code=404, detail="Audio file not found")
    return FileResponse(path, media_type="audio/wav", filename=safe_name)
