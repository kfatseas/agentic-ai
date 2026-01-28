# Run Worker
# Usage: .\scripts\run_worker.ps1

Write-Host "Starting local-agentic-services worker..." -ForegroundColor Green

# Activate virtual environment if it exists
if (Test-Path "venv\Scripts\Activate.ps1") {
    Write-Host "Activating virtual environment..." -ForegroundColor Yellow
    .\venv\Scripts\Activate.ps1
}

# Run the worker
python apps\worker\worker.py
