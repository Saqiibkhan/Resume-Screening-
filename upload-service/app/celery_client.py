import os

from app.celery_app import app


def enqueue_score_task(job_id: str):
    app.send_task("score_resume", args=[job_id])
