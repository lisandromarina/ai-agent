# AI-Agent-backend/run.ps1

# Activate backend virtual environment
Write-Host "Activating Python virtual environment..."
venv\Scripts\activate

# Run backend
Write-Host "Starting backend..."
python src/main.py