from celery import Celery
import os
import logging

from app.storage import get_job, update_job_status, save_result, get_result
from app.scoring import calculate_score

logger = logging.getLogger(__name__)

app = Celery(
    "worker",
    broker=os.environ.get("REDIS_URL", "redis://redis:6379/0"),
    backend=os.environ.get("REDIS_URL", "redis://redis:6379/0"),
)


def _extract_text(file_path: str) -> str:
    if file_path.lower().endswith(".docx"):
        try:
            import docx
            doc = docx.Document(file_path)
            return "\n".join([p.text for p in doc.paragraphs if p.text.strip()])
        except Exception:
            return ""
    with open(file_path, "r", errors="ignore") as f:
        return f.read()


@app.task(bind=True, name="score_resume", max_retries=3, retry_backoff=True, retry_backoff_max=60)
def score_resume(self, job_id: str):
    job = get_job(job_id)
    if job is None:
        logger.error("job_id=%s Job not found", job_id)
        update_job_status(job_id, "failed", error="Job not found")
        return {"job_id": job_id, "status": "failed", "error": "Job not found"}

    if job.get("status") == "completed":
        logger.info("job_id=%s Already completed, returning existing result", job_id)
        return get_result(job_id)

    if job.get("status") == "failed":
        logger.info("job_id=%s Already failed", job_id)
        return {
            "job_id": job_id,
            "status": "failed",
            "error": job.get("error"),
        }

    update_job_status(job_id, "processing")
    logger.info("job_id=%s Worker started processing", job_id)

    try:
        resume_path = os.path.join(os.environ.get("DATA_DIR", "/app/data"), "resumes", job["resume_file"])
        resume_text = _extract_text(resume_path)
        logger.info("job_id=%s Resume text extracted length=%d", job_id, len(resume_text))

        score = calculate_score(resume_text, job["job_description"])
        logger.info("job_id=%s Score calculated score=%s", job_id, score)

        result = {
            "job_id": job_id,
            "status": "completed",
            "score": score,
            "error": None,
        }
        save_result(job_id, result)
        update_job_status(job_id, "completed", score=score)

        logger.info("job_id=%s Result saved", job_id)
        return result

    except Exception as exc:
        logger.error("job_id=%s Processing failed error=%s", job_id, str(exc))
        update_job_status(job_id, "failed", error=str(exc))
        raise self.retry(exc=exc)
