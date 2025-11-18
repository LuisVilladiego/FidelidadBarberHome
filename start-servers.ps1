# Script para ejecutar ambos servidores de BarberHome

Write-Host "🚀 Iniciando servidores de BarberHome..." -ForegroundColor Green

# Función para ejecutar backend
function Start-Backend {
    Write-Host "`n📦 Iniciando Backend (FastAPI)..." -ForegroundColor Yellow
    Start-Process powershell -ArgumentList "-NoExit", "-Command", "cd '$PSScriptRoot\backend'; .\venv\Scripts\Activate.ps1; python main.py" -WindowStyle Normal
    Start-Sleep -Seconds 3
    Write-Host "✅ Backend iniciado en http://localhost:8000" -ForegroundColor Green
}

# Función para ejecutar frontend
function Start-Frontend {
    Write-Host "`n🎨 Iniciando Frontend (React/Vite)..." -ForegroundColor Yellow
    Start-Process powershell -ArgumentList "-NoExit", "-Command", "cd '$PSScriptRoot\frontend'; npm run dev" -WindowStyle Normal
    Start-Sleep -Seconds 3
    Write-Host "✅ Frontend iniciado en http://localhost:3000 o http://localhost:5173" -ForegroundColor Green
}

# Verificar que Docker esté ejecutándose
Write-Host "`n🐳 Verificando servicios de Docker..." -ForegroundColor Cyan
$dockerStatus = docker ps 2>&1
if ($LASTEXITCODE -eq 0) {
    Write-Host "✅ Docker está ejecutándose" -ForegroundColor Green
} else {
    Write-Host "⚠️  Docker no está ejecutándose. Ejecuta: docker-compose -f docker-compose-simple.yml up -d" -ForegroundColor Yellow
}

# Ejecutar servidores
Start-Backend
Start-Frontend

# Obtener IP local para acceso desde celular
Write-Host "`n🌐 Obteniendo IP local para acceso desde celular..." -ForegroundColor Cyan
$adapters = Get-NetIPAddress -AddressFamily IPv4 | Where-Object { 
    $_.IPAddress -notlike "127.*" -and 
    $_.IPAddress -notlike "169.254.*" 
} | Select-Object IPAddress, InterfaceAlias

if ($adapters) {
    $mainIP = ($adapters | Select-Object -First 1).IPAddress
    Write-Host "   ✓ IP local: $mainIP" -ForegroundColor Green
} else {
    Write-Host "   ⚠ No se pudo obtener IP local" -ForegroundColor Yellow
    $mainIP = $null
}

Write-Host "`n✨ Servidores iniciados!" -ForegroundColor Green
Write-Host "`n📱 URLs disponibles:" -ForegroundColor Cyan
Write-Host "   Frontend (Local): http://localhost:3000" -ForegroundColor White
if ($mainIP) {
    Write-Host "   Frontend (Red Local): http://$mainIP:3000" -ForegroundColor Yellow
    Write-Host "   → Usa esta URL en tu celular (misma red WiFi)" -ForegroundColor Gray
}
Write-Host "   Backend API: http://localhost:8000" -ForegroundColor White
Write-Host "   Documentación API: http://localhost:8000/docs" -ForegroundColor White
Write-Host "`n⚠️  Los servidores se ejecutan en ventanas separadas de PowerShell" -ForegroundColor Yellow
Write-Host "   Para detenerlos, cierra las ventanas o presiona Ctrl+C en cada una" -ForegroundColor Yellow
Write-Host "`n💡 Si no puedes acceder desde el celular, ejecuta: .\diagnostico-red.ps1" -ForegroundColor Cyan

