import os
import json

DATA_DIR = os.environ.get("DATA_DIR", "/app/data")
JOB_DIR = os.path.join(DATA_DIR, "jobs")
RESULT_DIR = os.path.join(DATA_DIR, "results")


def get_job(job_id: str) -> dict | None:
    job_path = os.path.join(JOB_DIR, f"{job_id}.json")
    if not os.path.exists(job_path):
        return None
    with open(job_path, "r") as f:
        return json.load(f)


def get_result(job_id: str) -> dict | None:
    result_path = os.path.join(RESULT_DIR, f"{job_id}.json")
    if not os.path.exists(result_path):
        return None
    with open(result_path, "r") as f:
        return json.load(f)
