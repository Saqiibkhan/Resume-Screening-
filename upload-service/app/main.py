import logging
import os
import uuid
from datetime import datetime

from fastapi import FastAPI, File, Form, UploadFile
from fastapi.responses import JSONResponse

from app.storage import save_resume, create_job
from app.celery_client import enqueue_score_task

logger = logging.getLogger(__name__)

app = FastAPI(title="Upload Service")

@app.get("/health")
def health():
    return {"status": "upload-service alive"}

@app.post("/upload")
def upload_resume(
    resume: UploadFile = File(...),
    job_description: str = Form(...),
):
    job_id = str(uuid.uuid4())
    logger.info("job_id=%s Upload received filename=%s", job_id, resume.filename)

    file_content = resume.file.read()
    _, resume_filename = save_resume(file_content, resume.filename)

    job = create_job(job_id, resume_filename, job_description)
    logger.info("job_id=%s Resume saved job=%s", job_id, resume_filename)
    logger.info("job_id=%s Task queued", job_id)

    enqueue_score_task(job_id)

    return JSONResponse(
        status_code=202,
        content={"job_id": job_id},
    )
