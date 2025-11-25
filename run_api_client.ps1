Write-Host "=== csv-ai-mapper API client demo ===" -ForegroundColor Cyan

# Ensure we are in the repo root
$scriptDir = Split-Path -Parent $MyInvocation.MyCommand.Path
Set-Location $scriptDir

Write-Host "Assuming API server is running at http://localhost:8000" -ForegroundColor Yellow
Write-Host "If not, start it with: python -m csv_ai_mapper serve-api" -ForegroundColor Yellow

python examples/api_client_example.py

Write-Host "`nAPI client demo completed. Check 'examples/api_hr_report.json' and 'examples/api_logistics_suggested_schema.json'." -ForegroundColor Green
