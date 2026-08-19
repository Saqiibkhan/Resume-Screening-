# Test scoring with realistic resumes
Write-Host "=== Testing Resume Scoring ===" -ForegroundColor Cyan

$jobDescription = "Looking for a Senior Python Backend Engineer with experience in FastAPI, Celery, Redis, and Docker. The candidate should have strong skills in backend development and API design."

$resumes = @(
    "data/resumes/sample_resume_1.txt",
    "data/resumes/sample_resume_2.txt",
    "data/resumes/sample_resume_3.txt"
)

foreach ($resume in $resumes) {
    $uploadOutput = curl.exe -s -X POST -F "resume=@$resume" -F "job_description=$jobDescription" http://localhost:8000/upload
    $jobId = ($uploadOutput | ConvertFrom-Json).job_id
    Write-Host "Uploaded $resume -> Job ID: $jobId" -ForegroundColor Green

    $maxAttempts = 10
    $attempt = 0
    $status = "pending"

    while ($attempt -lt $maxAttempts -and $status -eq "pending") {
        Start-Sleep -Seconds 2
        $result = Invoke-RestMethod -Uri "http://localhost:8001/results/$jobId"
        $status = $result.status
        $attempt++
    }

    if ($status -eq "completed") {
        Write-Host "  Status: $status | Score: $($result.score)%" -ForegroundColor $(if ($result.score -ge 70) {"Green"} elseif ($result.score -ge 40) {"Yellow"} else {"Red"})
    } else {
        Write-Host "  Status: $status" -ForegroundColor Red
    }
}

Write-Host "`n=== Testing with non-matching JD ===" -ForegroundColor Cyan

$badJD = "Looking for a graphic designer with experience in Photoshop and Illustrator"
$uploadOutput = curl.exe -s -X POST -F "resume=@data/resumes/sample_resume_1.txt" -F "job_description=$badJD" http://localhost:8000/upload
$jobId = ($uploadOutput | ConvertFrom-Json).job_id

$maxAttempts = 10
$attempt = 0
$status = "pending"
while ($attempt -lt $maxAttempts -and $status -eq "pending") {
    Start-Sleep -Seconds 2
    $result = Invoke-RestMethod -Uri "http://localhost:8001/results/$jobId"
    $status = $result.status
    $attempt++
}

if ($status -eq "completed") {
    Write-Host "  Status: $status | Score: $($result.score)%" -ForegroundColor Red
} else {
    Write-Host "  Status: $status" -ForegroundColor Red
}
