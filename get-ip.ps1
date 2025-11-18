# Script para obtener la IP local en Windows
# Ejecuta este script para ver tu IP local y acceder a la app desde el celular

Write-Host "========================================" -ForegroundColor Cyan
Write-Host "  BarberHome - Obtener IP Local" -ForegroundColor Cyan
Write-Host "========================================" -ForegroundColor Cyan
Write-Host ""

# Obtener todas las interfaces de red
$adapters = Get-NetIPAddress -AddressFamily IPv4 | Where-Object { 
    $_.IPAddress -notlike "127.*" -and 
    $_.IPAddress -notlike "169.254.*" 
} | Select-Object IPAddress, InterfaceAlias

if ($adapters) {
    Write-Host "IPs locales encontradas:" -ForegroundColor Green
    Write-Host ""
    
    foreach ($adapter in $adapters) {
        Write-Host "  $($adapter.IPAddress)" -ForegroundColor Yellow
        Write-Host "    Interfaz: $($adapter.InterfaceAlias)" -ForegroundColor Gray
        Write-Host ""
    }
    
    # Obtener la primera IP (generalmente la de WiFi)
    $mainIP = ($adapters | Select-Object -First 1).IPAddress
    
    Write-Host "========================================" -ForegroundColor Cyan
    Write-Host "  URL para acceder desde el celular:" -ForegroundColor Green
    Write-Host "  http://$mainIP:3000" -ForegroundColor Yellow -BackgroundColor Black
    Write-Host "========================================" -ForegroundColor Cyan
    Write-Host ""
    Write-Host "Instrucciones:" -ForegroundColor Cyan
    Write-Host "1. Asegúrate de que el frontend esté ejecutándose" -ForegroundColor White
    Write-Host "2. Conecta tu celular a la misma red WiFi" -ForegroundColor White
    Write-Host "3. Abre el navegador en tu celular y ve a la URL de arriba" -ForegroundColor White
    Write-Host ""
} else {
    Write-Host "No se encontraron IPs locales." -ForegroundColor Red
    Write-Host "Asegúrate de estar conectado a una red WiFi o Ethernet." -ForegroundColor Yellow
}

Write-Host ""
Write-Host "Presiona cualquier tecla para salir..."
$null = $Host.UI.RawUI.ReadKey("NoEcho,IncludeKeyDown")



