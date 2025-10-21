# Start Flower Monitoring Dashboard
# Run this in a dedicated PowerShell terminal

# Activate virtual environment
& ".\venv\Scripts\Activate.ps1"

Write-Host "Starting Flower Monitoring Dashboard..." -ForegroundColor Green
Write-Host "Access at: http://localhost:5555" -ForegroundColor Cyan

# Start Flower with correct argument order (broker must be before 'flower')
celery -A backend.crawler.tasks `
    --broker=redis://localhost:6379/1 `
    flower `
    --port=5555 `
    --persistent=True `
    --db=logs/flower.db `
    --max_tasks=10000
