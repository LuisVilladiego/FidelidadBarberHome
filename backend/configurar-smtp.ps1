# Script para configurar SMTP en BarberHome
# Ejecuta este script para configurar SMTP interactivamente

Write-Host "========================================" -ForegroundColor Cyan
Write-Host "  Configuración de SMTP para BarberHome" -ForegroundColor Cyan
Write-Host "========================================" -ForegroundColor Cyan
Write-Host ""

# Verificar si existe .env
$envPath = Join-Path $PSScriptRoot ".env"
$envExists = Test-Path $envPath

if ($envExists) {
    Write-Host "✓ Archivo .env encontrado" -ForegroundColor Green
    Write-Host ""
    Write-Host "¿Deseas sobrescribir la configuración SMTP existente? (S/N): " -NoNewline
    $sobrescribir = Read-Host
    if ($sobrescribir -ne "S" -and $sobrescribir -ne "s") {
        Write-Host "Operación cancelada." -ForegroundColor Yellow
        exit
    }
} else {
    Write-Host "⚠ Archivo .env no existe. Se creará uno nuevo." -ForegroundColor Yellow
    Write-Host ""
}

Write-Host ""
Write-Host "Selecciona tu proveedor de email:" -ForegroundColor Yellow
Write-Host "1. Gmail (Recomendado para desarrollo)"
Write-Host "2. Outlook/Hotmail"
Write-Host "3. Mailtrap (Para pruebas - no envía emails reales)"
Write-Host "4. Otro (configuración manual)"
Write-Host ""
Write-Host "Opción (1-4): " -NoNewline
$opcion = Read-Host

$smtpHost = ""
$smtpPort = ""
$smtpTLS = ""

switch ($opcion) {
    "1" {
        $smtpHost = "smtp.gmail.com"
        $smtpPort = "587"
        $smtpTLS = "true"
        Write-Host ""
        Write-Host "⚠ IMPORTANTE para Gmail:" -ForegroundColor Yellow
        Write-Host "   Necesitas crear una 'Contraseña de aplicación' en Google"
        Write-Host "   Visita: https://myaccount.google.com/apppasswords"
        Write-Host "   O: https://support.google.com/accounts/answer/185833"
        Write-Host ""
    }
    "2" {
        $smtpHost = "smtp-mail.outlook.com"
        $smtpPort = "587"
        $smtpTLS = "true"
    }
    "3" {
        $smtpHost = "sandbox.smtp.mailtrap.io"
        $smtpPort = "2525"
        $smtpTLS = "false"
        Write-Host ""
        Write-Host "ℹ Mailtrap es un servicio para probar emails sin enviarlos realmente"
        Write-Host "   Regístrate en: https://mailtrap.io/"
        Write-Host ""
    }
    "4" {
        Write-Host ""
        Write-Host "Servidor SMTP: " -NoNewline
        $smtpHost = Read-Host
        Write-Host "Puerto SMTP (587 para TLS, 465 para SSL): " -NoNewline
        $smtpPort = Read-Host
        Write-Host "¿Usar TLS? (S/N): " -NoNewline
        $tlsResp = Read-Host
        $smtpTLS = if ($tlsResp -eq "S" -or $tlsResp -eq "s") { "true" } else { "false" }
    }
    default {
        Write-Host "Opción inválida. Saliendo..." -ForegroundColor Red
        exit
    }
}

Write-Host ""
Write-Host "Email/Usuario SMTP: " -NoNewline
$smtpUsername = Read-Host

Write-Host "Contraseña SMTP (o contraseña de aplicación para Gmail): " -NoNewline
$smtpPassword = Read-Host -AsSecureString
$smtpPasswordPlain = [Runtime.InteropServices.Marshal]::PtrToStringAuto(
    [Runtime.InteropServices.Marshal]::SecureStringToBSTR($smtpPassword)
)

# Leer .env existente o crear uno nuevo
$envContent = @()
if ($envExists) {
    $envContent = Get-Content $envPath
    # Eliminar líneas SMTP existentes
    $envContent = $envContent | Where-Object { 
        $_ -notmatch "^SMTP_" -and $_ -notmatch "^#.*SMTP"
    }
}

# Agregar configuración SMTP
$envContent += ""
$envContent += "# Email (SMTP) - Configurado automáticamente"
$envContent += "SMTP_HOST=$smtpHost"
$envContent += "SMTP_PORT=$smtpPort"
$envContent += "SMTP_USERNAME=$smtpUsername"
$envContent += "SMTP_PASSWORD=$smtpPasswordPlain"
$envContent += "SMTP_TLS=$smtpTLS"

# Escribir archivo .env
$envContent | Set-Content $envPath -Encoding UTF8

Write-Host ""
Write-Host "========================================" -ForegroundColor Green
Write-Host "  ✓ Configuración SMTP guardada" -ForegroundColor Green
Write-Host "========================================" -ForegroundColor Green
Write-Host ""
Write-Host "Archivo: $envPath" -ForegroundColor Cyan
Write-Host ""
Write-Host "Próximos pasos:" -ForegroundColor Yellow
Write-Host "1. Reinicia el servidor backend para aplicar los cambios"
Write-Host "2. Prueba el envío de emails solicitando un código de recuperación"
Write-Host ""
Write-Host "Para verificar la configuración, revisa los logs del backend al iniciar."
Write-Host ""

