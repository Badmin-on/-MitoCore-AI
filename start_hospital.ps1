# start_hospital.ps1
# Unified Entry Point for Organic Hospital AI Hub

Write-Host "🚀 Launching MitoCore-AI..." -ForegroundColor Cyan

# 1. Dependency Check (Auto-Healing)
if ((-not (Test-Path "ui/node_modules")) -or (-not (Test-Path "venv"))) {
    Write-Host "[!] Missing dependencies detected. Initiating Auto-Setup..." -ForegroundColor Yellow
    ./setup_hospital.ps1
}

# 2. Start Backend (Async)
Start-Process powershell -ArgumentList "-NoExit", "-Command", "cd src; ../venv/Scripts/python hospital_nucleus.py" -WindowStyle Normal
Write-Host "[+] Backend Nucleus Online (Port 8000)" -ForegroundColor Green

# 3. Start Frontend (Async)
Start-Process powershell -ArgumentList "-NoExit", "-Command", "cd ui; npm run dev" -WindowStyle Normal
Write-Host "[+] Premium Bio-Interface Online (Vite Dev Server)" -ForegroundColor Green

Write-Host "`n✨ Ready. Open http://localhost:5173 in your browser." -ForegroundColor White
