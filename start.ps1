# ELS Startup Script for Windows
# Clears ports and starts backend + frontend sequentially

param(
    [switch]$SkipBackend,
    [switch]$SkipFrontend,
    [switch]$DockerMode
)

$ports = @(3000, 8000)
$ErrorActionPreference = "SilentlyContinue"

Write-Host "======================================================" -ForegroundColor Cyan
Write-Host "     Event Logistics Swarm - Startup Script           " -ForegroundColor Cyan
Write-Host "======================================================" -ForegroundColor Cyan
Write-Host ""

# Function to kill process by port
function Kill-ProcessByPort {
    param([int]$Port)
    
    Write-Host "Checking port $Port..." -ForegroundColor Yellow
    
    # Find PID using the port
    $connection = Get-NetTCPConnection -LocalPort $Port -State Listen 2>$null
    if ($connection) {
        $pid = $connection.OwningProcess
        $process = Get-Process -Id $pid -ErrorAction SilentlyContinue
        if ($process) {
            Write-Host "  Found process: $($process.ProcessName) (PID: $pid)" -ForegroundColor Red
            Stop-Process -Id $pid -Force
            Write-Host "  Killed process on port $Port" -ForegroundColor Green
            Start-Sleep -Milliseconds 500
        }
    } else {
        Write-Host "  Port $Port is free" -ForegroundColor Green
    }
}

# Clear ports
Write-Host "Step 1: Clearing ports..." -ForegroundColor Cyan
foreach ($port in $ports) {
    Kill-ProcessByPort -Port $port
}
Write-Host ""

# Check for .env file
$envPath = Join-Path $PSScriptRoot "backend\.env"
if (-not (Test-Path $envPath)) {
    $examplePath = Join-Path $PSScriptRoot "backend\.env.example"
    if (Test-Path $examplePath) {
        Write-Host "WARNING: backend/.env not found!" -ForegroundColor Yellow
        Write-Host "   Copying from .env.example..." -ForegroundColor Yellow
        Copy-Item $examplePath $envPath
        Write-Host "   Please edit backend/.env and add your OPENAI_API_KEY" -ForegroundColor Yellow
        Write-Host ""
    }
}

if ($DockerMode) {
    Write-Host "Step 2: Starting with Docker Compose..." -ForegroundColor Cyan
    docker compose up -d
    if ($LASTEXITCODE -ne 0) {
        Write-Host "Docker failed. Falling back to local mode..." -ForegroundColor Red
        $DockerMode = $false
    }
}

if (-not $DockerMode) {
    # Start Backend
    if (-not $SkipBackend) {
        Write-Host "Step 2: Starting Backend (Port 8000)..." -ForegroundColor Cyan
        
        $backendPath = Join-Path $PSScriptRoot "backend"
        $venvPython = Join-Path $backendPath "venv\Scripts\python.exe"
        
        if (-not (Test-Path $venvPython)) {
            Write-Host "  Creating Python virtual environment..." -ForegroundColor Yellow
            & python -m venv (Join-Path $backendPath "venv")
        }
        
        # Check dependencies
        & $venvPython -c "import fastapi" 2>$null
        if ($LASTEXITCODE -ne 0) {
            Write-Host "  Installing dependencies..." -ForegroundColor Yellow
            & $venvPython -m pip install -r (Join-Path $backendPath "requirements.txt") --quiet
        }
        
        # Start backend in new window
        $backendCmd = "cd '$backendPath'; .\venv\Scripts\activate; uvicorn main:app --reload --port 8000"
        Start-Process powershell -ArgumentList "-NoExit", "-Command", $backendCmd -WindowStyle Normal
        
        Write-Host "  Waiting for backend to start..." -ForegroundColor Yellow
        $retries = 0
        $maxRetries = 30
        $backendReady = $false
        
        while ($retries -lt $maxRetries -and -not $backendReady) {
            Start-Sleep -Milliseconds 500
            try {
                $response = Invoke-WebRequest -Uri "http://127.0.0.1:8000/health" -UseBasicParsing -TimeoutSec 2
                if ($response.StatusCode -eq 200) {
                    $backendReady = $true
                }
            } catch {
                $retries++
            }
        }
        
        if ($backendReady) {
            Write-Host "  [OK] Backend ready at http://127.0.0.1:8000" -ForegroundColor Green
        } else {
            Write-Host "  [!] Backend may still be starting..." -ForegroundColor Yellow
        }
        Write-Host ""
    }
    
    # Start Frontend
    if (-not $SkipFrontend) {
        Write-Host "Step 3: Starting Frontend (Port 3000)..." -ForegroundColor Cyan
        
        $frontendPath = Join-Path $PSScriptRoot "frontend"
        
        # Check node_modules
        if (-not (Test-Path (Join-Path $frontendPath "node_modules"))) {
            Write-Host "  Installing npm dependencies..." -ForegroundColor Yellow
            & npm install --prefix $frontendPath
        }
        
        # Start frontend in new window
        $frontendCmd = "cd '$frontendPath'; npm run dev"
        Start-Process powershell -ArgumentList "-NoExit", "-Command", $frontendCmd -WindowStyle Normal
        
        Write-Host "  Waiting for frontend to start..." -ForegroundColor Yellow
        Start-Sleep -Seconds 3
        Write-Host "  [OK] Frontend starting at http://localhost:3000" -ForegroundColor Green
        Write-Host ""
    }
}

Write-Host "======================================================" -ForegroundColor Cyan
Write-Host "  [OK] ELS is starting up!" -ForegroundColor Green
Write-Host "======================================================" -ForegroundColor Cyan
Write-Host ""
Write-Host "  Frontend:  http://localhost:3000" -ForegroundColor White
Write-Host "  Backend:   http://127.0.0.1:8000" -ForegroundColor White
Write-Host "  API Docs:  http://127.0.0.1:8000/docs" -ForegroundColor White
Write-Host "  Health:    http://127.0.0.1:8000/health" -ForegroundColor White
Write-Host ""
Write-Host "Press Ctrl+C in the server windows to stop." -ForegroundColor Gray
Write-Host ""

# Keep window open
if (-not $DockerMode) {
    Write-Host "[OK] Servers are running in separate windows." -ForegroundColor Green
    Write-Host "This window can be closed." -ForegroundColor Gray
}
