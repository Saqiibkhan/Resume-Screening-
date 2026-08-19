# Resume Screening Pipeline - Test Script
# Run this from the project root directory

Write-Host "=== Phase 1: Health Checks ===" -ForegroundColor Cyan

try {
    $health1 = Invoke-RestMethod -Uri http://localhost:8000/health
    Write-Host "Upload Service: $($health1.status)" -ForegroundColor Green
} catch {
    Write-Host "Upload Service: DOWN" -ForegroundColor Red
}

try {
    $health2 = Invoke-RestMethod -Uri http://localhost:8001/health
    Write-Host "Results Service: $($health2.status)" -ForegroundColor Green
} catch {
    Write-Host "Results Service: DOWN" -ForegroundColor Red
}

Write-Host "`n=== Phase 2: Upload Resume ===" -ForegroundColor Cyan

$testResume = "C:\Users\Fa-20\OneDrive\Desktop\nxb intern\test\resume-screening-pipeline\data\resumes\test_resume.txt"
Set-Content -Path $testResume -Value "Python developer with experience in FastAPI, Celery, Redis, and Docker. Skilled in backend development and API design."

$uploadOutput = curl.exe -s -X POST -F "resume=@$testResume" -F "job_description=Looking for a Python backend engineer with experience in FastAPI and Celery" http://localhost:8000/upload
Write-Host "Upload response: $uploadOutput"

$jobId = ($uploadOutput | ConvertFrom-Json).job_id
Write-Host "Job ID: $jobId" -ForegroundColor Green

Write-Host "`n=== Phase 3: Check Result ===" -ForegroundColor Cyan

$maxAttempts = 10
$attempt = 0
$status = "pending"

while ($attempt -lt $maxAttempts -and $status -eq "pending") {
    Start-Sleep -Seconds 2
    $result = Invoke-RestMethod -Uri "http://localhost:8001/results/$jobId"
    $status = $result.status
    $attempt++
    Write-Host "Attempt $attempt : Status = $status"
}

if ($status -eq "completed") {
    Write-Host "Score: $($result.score)" -ForegroundColor Green
} elseif ($status -eq "failed") {
    Write-Host "Failed: $($result.error)" -ForegroundColor Red
} else {
    Write-Host "Timeout waiting for result" -ForegroundColor Yellow
}

Write-Host "`n=== Phase 4: Verify Files ===" -ForegroundColor Cyan

$jobFile = Get-ChildItem "C:\Users\Fa-20\OneDrive\Desktop\nxb intern\test\resume-screening-pipeline\data\jobs\$jobId.json" -ErrorAction SilentlyContinue
$resultFile = Get-ChildItem "C:\Users\Fa-20\OneDrive\Desktop\nxb intern\test\resume-screening-pipeline\data\results\$jobId.json" -ErrorAction SilentlyContinue

if ($jobFile) {
    Write-Host "Job file exists: $($jobFile.FullName)" -ForegroundColor Green
} else {
    Write-Host "Job file missing" -ForegroundColor Red
}

if ($resultFile) {
    Write-Host "Result file exists: $($resultFile.FullName)" -ForegroundColor Green
} else {
    Write-Host "Result file missing" -ForegroundColor Red
}

Write-Host "`n=== Tests Complete ===" -ForegroundColor Cyan
