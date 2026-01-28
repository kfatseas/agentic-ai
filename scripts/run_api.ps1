# Run API Server
# Usage: .\scripts\run_api.ps1

Write-Host "Starting local-agentic-services API server..." -ForegroundColor Green

# Activate virtual environment if it exists
if (Test-Path "venv\Scripts\Activate.ps1") {
    Write-Host "Activating virtual environment..." -ForegroundColor Yellow
    .\venv\Scripts\Activate.ps1
}

# Run the API server
python -m uvicorn apps.api.main:app --host 0.0.0.0 --port 8000 --reload
