# Script de configuracion de email para usuarios (no desarrolladores)
# Este script te guiara paso a paso para configurar el envio de emails

Write-Host "========================================" -ForegroundColor Cyan
Write-Host "  Configuracion de Email para BarberHome" -ForegroundColor Cyan
Write-Host "========================================" -ForegroundColor Cyan
Write-Host ""
Write-Host "Este asistente te ayudara a configurar el envio de emails" -ForegroundColor Yellow
Write-Host "para que los usuarios reciban los codigos de recuperacion" -ForegroundColor Yellow
Write-Host ""

# Verificar si existe .env
$envPath = Join-Path $PSScriptRoot ".env"
$envExists = Test-Path $envPath

if (-not $envExists) {
    Write-Host "El archivo .env no existe. Se creara uno nuevo." -ForegroundColor Yellow
    Write-Host ""
}

Write-Host "Vamos a configurar Gmail para enviar emails." -ForegroundColor Green
Write-Host ""
Write-Host "PASO 1: Crear Contrasena de Aplicacion en Google" -ForegroundColor Cyan
Write-Host ""
Write-Host "Para que Gmail funcione, necesitas crear una 'Contrasena de aplicacion':" -ForegroundColor White
Write-Host ""
Write-Host "1. Abre tu navegador y ve a:" -ForegroundColor Yellow
Write-Host "   https://myaccount.google.com/apppasswords" -ForegroundColor Cyan
Write-Host ""
Write-Host "2. Si te pide activar la verificacion en 2 pasos, activala primero" -ForegroundColor White
Write-Host ""
Write-Host "3. En 'Contrasenas de aplicaciones':" -ForegroundColor White
Write-Host "   - Selecciona 'Correo'" -ForegroundColor Gray
Write-Host "   - Selecciona 'Otro (nombre personalizado)'" -ForegroundColor Gray
Write-Host "   - Escribe: BarberHome" -ForegroundColor Gray
Write-Host "   - Haz clic en 'Generar'" -ForegroundColor Gray
Write-Host ""
Write-Host "4. Copia la contrasena de 16 caracteres que aparece" -ForegroundColor White
Write-Host "   (Formato: abcd efgh ijkl mnop)" -ForegroundColor Gray
Write-Host ""
Write-Host "Presiona Enter cuando hayas creado la contrasena de aplicacion..." -ForegroundColor Yellow
$null = Read-Host

Write-Host ""
Write-Host "PASO 2: Ingresar tus credenciales" -ForegroundColor Cyan
Write-Host ""

Write-Host "Ingresa tu email de Gmail:" -ForegroundColor Yellow
Write-Host "(Ejemplo: miemail@gmail.com)" -ForegroundColor Gray
Write-Host "Email: " -NoNewline
$email = Read-Host

if (-not $email -or -not $email.Contains("@")) {
    Write-Host "Email invalido. Saliendo..." -ForegroundColor Red
    exit
}

Write-Host ""
Write-Host "Ingresa la contrasena de aplicacion que copiaste:" -ForegroundColor Yellow
Write-Host "(La de 16 caracteres, ejemplo: abcd efgh ijkl mnop)" -ForegroundColor Gray
Write-Host "Contrasena: " -NoNewline
$password = Read-Host -AsSecureString
$passwordPlain = [Runtime.InteropServices.Marshal]::PtrToStringAuto(
    [Runtime.InteropServices.Marshal]::SecureStringToBSTR($password)
)

Write-Host ""
Write-Host "Configurando..." -ForegroundColor Green

# Leer .env existente o crear uno nuevo
$envContent = @()
if ($envExists) {
    $envContent = Get-Content $envPath
    # Eliminar lineas SMTP existentes
    $envContent = $envContent | Where-Object { 
        $_ -notmatch "^SMTP_" -and $_ -notmatch "^#.*SMTP" -and $_ -notmatch "^#.*Email"
    }
} else {
    # Crear contenido basico
    $envContent = @(
        "# Configuracion de BarberHome Backend",
        "",
        "# Entorno",
        "ENVIRONMENT=development",
        "DEBUG=true",
        "",
        "# Base de datos",
        "DATABASE_URL=postgresql://barberhome:barberhome123@localhost:5432/barberhome",
        "",
        "# Redis",
        "REDIS_URL=redis://localhost:6379/0",
        "",
        "# JWT",
        "SECRET_KEY=your-secret-key-change-in-production",
        ""
    )
}

# Agregar configuracion SMTP
$envContent += ""
$envContent += "# Email (SMTP) - Configurado automaticamente"
$envContent += "SMTP_HOST=smtp.gmail.com"
$envContent += "SMTP_PORT=587"
$envContent += "SMTP_USERNAME=$email"
$envContent += "SMTP_PASSWORD=$passwordPlain"
$envContent += "SMTP_TLS=true"

# Escribir archivo .env
$envContent | Set-Content $envPath -Encoding UTF8

Write-Host ""
Write-Host "========================================" -ForegroundColor Green
Write-Host "  Configuracion guardada" -ForegroundColor Green
Write-Host "========================================" -ForegroundColor Green
Write-Host ""
Write-Host "Email configurado: $email" -ForegroundColor Cyan
Write-Host ""
Write-Host "PROXIMOS PASOS:" -ForegroundColor Yellow
Write-Host ""
Write-Host "1. Reinicia el servidor backend:" -ForegroundColor White
Write-Host "   - Deten el servidor actual (Ctrl+C)" -ForegroundColor Gray
Write-Host "   - Inicialo de nuevo con: python main.py" -ForegroundColor Gray
Write-Host ""
Write-Host "2. Al iniciar, deberias ver:" -ForegroundColor White
Write-Host "   Servicio de email configurado" -ForegroundColor Green
Write-Host ""
Write-Host "3. Prueba solicitando un codigo de recuperacion de contrasena" -ForegroundColor White
Write-Host "   desde el frontend. Deberias recibir el email en tu correo." -ForegroundColor Gray
Write-Host ""
Write-Host "4. Si quieres probar la configuracion ahora, ejecuta:" -ForegroundColor White
Write-Host '   python test-smtp.py' -ForegroundColor Cyan
Write-Host ""
