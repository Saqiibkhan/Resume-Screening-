import logging

from fastapi import FastAPI, HTTPException

from app.storage import get_job, get_result

logger = logging.getLogger(__name__)

app = FastAPI(title="Results Service")

@app.get("/health")
def health():
    return {"status": "results-service alive"}

@app.get("/results/{job_id}")
def get_result_endpoint(job_id: str):
    logger.info("job_id=%s Result requested", job_id)

    result = get_result(job_id)
    if result:
        logger.info("job_id=%s Returning completed result", job_id)
        return result

    job = get_job(job_id)
    if job is None:
        logger.error("job_id=%s Job not found", job_id)
        raise HTTPException(status_code=404, detail="Job not found")

    logger.info("job_id=%s Returning %s result", job_id, job["status"])
    return {
        "job_id": job_id,
        "status": job["status"],
        "error": job.get("error"),
    }
