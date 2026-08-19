import os
import uuid
import json
from datetime import datetime

DATA_DIR = os.environ.get("DATA_DIR", "/app/data")
RESUME_DIR = os.path.join(DATA_DIR, "resumes")
JOB_DIR = os.path.join(DATA_DIR, "jobs")

os.makedirs(RESUME_DIR, exist_ok=True)
os.makedirs(JOB_DIR, exist_ok=True)


def save_resume(file_content: bytes, filename: str) -> tuple[str, str]:
    job_id = str(uuid.uuid4())
    ext = os.path.splitext(filename)[1]
    resume_filename = f"resume_{job_id}{ext}"
    resume_path = os.path.join(RESUME_DIR, resume_filename)

    with open(resume_path, "wb") as f:
        f.write(file_content)

    return job_id, resume_filename


def create_job(job_id: str, resume_filename: str, job_description: str) -> dict:
    job = {
        "job_id": job_id,
        "status": "pending",
        "resume_file": resume_filename,
        "job_description": job_description,
        "created_at": datetime.utcnow().isoformat(),
        "score": None,
        "error": None,
    }
    job_path = os.path.join(JOB_DIR, f"{job_id}.json")
    with open(job_path, "w") as f:
        json.dump(job, f, indent=2)
    return job
