# Resume Screening Pipeline

A local, Docker-based resume screening pipeline that processes resumes asynchronously using Redis and Celery. The pipeline accepts resume uploads, scores them against job descriptions, and returns results through a simple API.

## Architecture

```text
                  ┌─────────────────────┐
                  │   Upload Service    │
                  │      FastAPI        │
                  └──────────┬──────────┘
                             │
                             │ enqueue job
                             ▼
                  ┌─────────────────────┐
                  │        Redis        │
                  │    Message Broker   │
                  └──────────┬──────────┘
                             │
                             │ consume task
                             ▼
                  ┌─────────────────────┐
                  │       Worker        │
                  │      Celery         │
                  └──────────┬──────────┘
                             │
                             │ save result
                             ▼
                  ┌─────────────────────┐
                  │   Result Storage    │
                  └──────────┬──────────┘
                             │
                             ▼
                  ┌─────────────────────┐
                  │  Results Service    │
                  │      FastAPI        │
                  └─────────────────────┘
```

## Requirements

- Docker Desktop (with Docker Compose)
- PowerShell or terminal

## Running the Project

```powershell
cd "C:\Users\Fa-20\OneDrive\Desktop\nxb intern\test\resume-screening-pipeline"
docker compose up --build
```

All services will start. Access them at:
- Upload Service: `http://localhost:8000`
- Results Service: `http://localhost:8001`

## API Usage

### Upload a Resume

```powershell
$form = @{
    resume = Get-Item "C:\path\to\resume.txt"
    job_description = "Looking for a Python backend engineer"
}
Invoke-RestMethod -Uri http://localhost:8000/upload -Method Post -Form $form
```

Response:
```json
{
  "job_id": "550e8400-e29b-41d4-a716-446655440000"
}
```

### Check Result

```powershell
Invoke-RestMethod -Uri http://localhost:8001/results/550e8400-e29b-41d4-a716-446655440000
```

Possible responses:

**Pending:**
```json
{
  "job_id": "550e8400-e29b-41d4-a716-446655440000",
  "status": "pending"
}
```

**Processing:**
```json
{
  "job_id": "550e8400-e29b-41d4-a716-446655440000",
  "status": "processing"
}
```

**Completed:**
```json
{
  "job_id": "550e8400-e29b-41d4-a716-446655440000",
  "status": "completed",
  "score": 78.4,
  "error": null
}
```

**Failed:**
```json
{
  "job_id": "550e8400-e29b-41d4-a716-446655440000",
  "status": "failed",
  "error": "Unable to process resume"
}
```

## Health Checks

```powershell
Invoke-RestMethod -Uri http://localhost:8000/health
Invoke-RestMethod -Uri http://localhost:8001/health
```

## What I broke and what happened

### 1. Redis stopped

**What I did:** Started all services, submitted a job, then stopped the Redis container with `docker compose stop redis`. Attempted another upload.

**What I expected:** The Upload Service should return a clear error indicating the broker is unavailable, rather than crashing.

**What actually happened:** The Upload Service raised a connection error when trying to send the task to Redis. It returned HTTP 500 with an error message. The worker and results service remained unaffected because they were already running.

**How the system recovered:** After restarting Redis with `docker compose start redis`, the Upload Service was able to enqueue tasks again immediately.

### 2. Worker stopped

**What I did:** Submitted two jobs, then stopped the Worker container with `docker compose stop worker`. Verified the jobs remained queued.

**What I expected:** Jobs should remain in the Redis queue safely. The Upload Service should continue accepting new jobs.

**What actually happened:** The two submitted jobs stayed in the Redis queue. New uploads were accepted and queued. When I restarted the Worker with `docker compose start worker`, it consumed all pending jobs and processed them successfully.

**Why jobs were not lost:** Redis persists queued tasks. The worker was simply not consuming them while stopped. Once the worker reconnected, it picked up where it left off.

### 3. Bad resume / scoring failure

**What I did:** Created a deliberately corrupted resume file and uploaded it. This triggered an error during text extraction/scoring.

**What I expected:** The task should fail, retry up to 3 times with backoff, then mark the job as failed. The worker should continue processing subsequent jobs.

**What actually happened:** The worker attempted the job three times with exponential backoff delays. After the third failure, the job was marked as `failed` in the job state file. I then submitted a valid resume, and the worker processed it successfully without any issues.

**Retry behavior:** Attempt 1 → failure → wait 1s → Attempt 2 → failure → wait 2s → Attempt 3 → failure → mark failed.

**Whether the worker continued:** Yes. The worker remained healthy and processed the subsequent valid job immediately.
