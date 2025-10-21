# Start NLP Worker
# Run this in a dedicated terminal window

Write-Host "========================================" -ForegroundColor Cyan
Write-Host "  STARTING NLP WORKER" -ForegroundColor Cyan
Write-Host "========================================" -ForegroundColor Cyan
Write-Host ""

# Activate virtual environment
Write-Host "Activating virtual environment..." -ForegroundColor Yellow
& .\venv\Scripts\Activate.ps1

Write-Host ""
Write-Host "Starting NLP worker..." -ForegroundColor Yellow
Write-Host "Queue: nlp_queue" -ForegroundColor White
Write-Host "Node: nlp@$env:COMPUTERNAME" -ForegroundColor White
Write-Host "Concurrency: 3" -ForegroundColor White
Write-Host "Events: ENABLED (-E flag)" -ForegroundColor White
Write-Host ""
Write-Host "Watch for NLP model loading:" -ForegroundColor Yellow
Write-Host "   [INFO] Loading NLP model from models/cyberbert" -ForegroundColor Green
Write-Host "   [INFO] Loaded PyTorch model on cpu" -ForegroundColor Green
Write-Host ""
Write-Host "Press Ctrl+C to stop the worker" -ForegroundColor Gray
Write-Host "========================================" -ForegroundColor Cyan
Write-Host ""

# Start NLP worker
celery -A backend.nlp.tasks worker --loglevel=info --pool=solo --concurrency=3 -Q nlp_queue -n nlp@$env:COMPUTERNAME -E
