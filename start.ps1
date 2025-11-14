# Quick start script for the analytics system
Write-Host "Starting Analytics System..." -ForegroundColor Green

# Start ingestion API
Write-Host "`nStarting Ingestion API on port 8000..." -ForegroundColor Cyan
Start-Process python -ArgumentList "ingestion_flask.py" -WindowStyle Normal -WorkingDirectory $PSScriptRoot

# Start reporting API
Write-Host "Starting Reporting API on port 8001..." -ForegroundColor Cyan
Start-Process python -ArgumentList "reporting_flask.py" -WindowStyle Normal -WorkingDirectory $PSScriptRoot

# Start processor worker
Write-Host "Starting Processor Worker..." -ForegroundColor Cyan
Start-Process python -ArgumentList "processor\worker.py" -WindowStyle Normal -WorkingDirectory $PSScriptRoot

Write-Host "`n✅ All services started!" -ForegroundColor Green
Write-Host "`nServices running at:" -ForegroundColor Yellow
Write-Host "  - Ingestion API: http://localhost:8000"
Write-Host "  - Reporting API: http://localhost:8001"
Write-Host "  - Processor Worker: (background)"
Write-Host "`nTo test the system, run:" -ForegroundColor Yellow
Write-Host "  python test_system.py"
Write-Host "`nTo stop all services, close the Python windows or run:" -ForegroundColor Yellow
Write-Host "  Get-Process python | Where-Object Path -like '*\.venv\*' | Stop-Process"
