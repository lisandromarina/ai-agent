# AI-Agent-backend/run-all.ps1

# 1. Start backend in a new PowerShell window
Write-Host "Launching backend..."
Start-Process powershell -ArgumentList "-NoExit", "-File `"$PSScriptRoot\run.ps1`""

# 2. Start frontend in a new PowerShell window
Write-Host "Launching frontend..."
$frontendPath = Join-Path $PSScriptRoot "..\AI-Agent-ui\run.ps1"
Start-Process powershell -ArgumentList "-NoExit", "-File `"$frontendPath`""