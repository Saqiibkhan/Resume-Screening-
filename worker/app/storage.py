import os
import json

DATA_DIR = os.environ.get("DATA_DIR", "/app/data")
JOB_DIR = os.path.join(DATA_DIR, "jobs")
RESULT_DIR = os.path.join(DATA_DIR, "results")

os.makedirs(JOB_DIR, exist_ok=True)
os.makedirs(RESULT_DIR, exist_ok=True)


def get_job(job_id: str) -> dict | None:
    job_path = os.path.join(JOB_DIR, f"{job_id}.json")
    if not os.path.exists(job_path):
        return None
    with open(job_path, "r") as f:
        return json.load(f)


def update_job_status(job_id: str, status: str, score=None, error=None):
    job = get_job(job_id)
    if job is None:
        return
    job["status"] = status
    if score is not None:
        job["score"] = score
    if error is not None:
        job["error"] = error
    job_path = os.path.join(JOB_DIR, f"{job_id}.json")
    with open(job_path, "w") as f:
        json.dump(job, f, indent=2)


def save_result(job_id: str, result: dict):
    result_path = os.path.join(RESULT_DIR, f"{job_id}.json")
    with open(result_path, "w") as f:
        json.dump(result, f, indent=2)


def get_result(job_id: str) -> dict | None:
    result_path = os.path.join(RESULT_DIR, f"{job_id}.json")
    if not os.path.exists(result_path):
        return None
    with open(result_path, "r") as f:
        return json.load(f)
