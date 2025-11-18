"""
Script para probar la configuración SMTP
Ejecuta este script para verificar que SMTP está configurado correctamente
"""
import os
import sys
from pathlib import Path

# Agregar el directorio del proyecto al path
sys.path.insert(0, str(Path(__file__).parent))

from app.core.config import settings
import smtplib
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart

def test_smtp():
    """Probar conexión SMTP"""
    print("=" * 70)
    print("  Prueba de Configuración SMTP")
    print("=" * 70)
    print()
    
    # Verificar configuración
    print("📋 Verificando configuración...")
    print(f"   SMTP_HOST: {settings.SMTP_HOST or '(no configurado)'}")
    print(f"   SMTP_PORT: {settings.SMTP_PORT}")
    print(f"   SMTP_USERNAME: {settings.SMTP_USERNAME or '(no configurado)'}")
    print(f"   SMTP_PASSWORD: {'*' * len(settings.SMTP_PASSWORD) if settings.SMTP_PASSWORD else '(no configurado)'}")
    print(f"   SMTP_TLS: {settings.SMTP_TLS}")
    print()
    
    # Verificar si está configurado
    if not settings.SMTP_HOST or not settings.SMTP_USERNAME or not settings.SMTP_PASSWORD:
        print("❌ ERROR: SMTP no está completamente configurado")
        print()
        print("💡 Para configurar SMTP:")
        print("   1. Edita el archivo backend/.env")
        print("   2. Reemplaza los valores de ejemplo con tus credenciales reales:")
        print("      SMTP_USERNAME=tu_email_real@gmail.com")
        print("      SMTP_PASSWORD=tu_contraseña_de_aplicación_real")
        print("   3. Reinicia el backend")
        print()
        return False
    
    # Verificar si son valores de ejemplo
    if "tu_email" in settings.SMTP_USERNAME or "tu_contraseña" in settings.SMTP_PASSWORD:
        print("⚠️  ADVERTENCIA: Parece que estás usando valores de ejemplo")
        print("   Asegúrate de haber reemplazado:")
        print("   - 'tu_email@gmail.com' por tu email real")
        print("   - 'tu_contraseña_de_aplicación' por tu contraseña real")
        print()
        respuesta = input("¿Deseas continuar con la prueba de todas formas? (S/N): ")
        if respuesta.upper() != 'S':
            return False
    
    # Probar conexión
    print("🔌 Probando conexión SMTP...")
    try:
        with smtplib.SMTP(settings.SMTP_HOST, settings.SMTP_PORT, timeout=10) as server:
            print(f"   ✓ Conectado a {settings.SMTP_HOST}:{settings.SMTP_PORT}")
            
            if settings.SMTP_TLS:
                print("   🔒 Iniciando TLS...")
                server.starttls()
                print("   ✓ TLS iniciado")
            
            print("   🔐 Autenticando...")
            server.login(settings.SMTP_USERNAME, settings.SMTP_PASSWORD)
            print("   ✓ Autenticación exitosa")
            
            print()
            print("✅ ¡Configuración SMTP correcta!")
            print()
            print("💡 Ahora puedes probar enviando un email de prueba:")
            test_email = input("   ¿Enviar email de prueba? Ingresa un email de destino (o Enter para saltar): ")
            
            if test_email and "@" in test_email:
                print(f"   📧 Enviando email de prueba a {test_email}...")
                message = MIMEMultipart("alternative")
                message["Subject"] = "Prueba de Email - BarberHome"
                message["From"] = settings.SMTP_USERNAME
                message["To"] = test_email
                
                text = "Este es un email de prueba de BarberHome. Si recibes esto, SMTP está funcionando correctamente."
                html = f"<html><body><h2>Prueba de Email - BarberHome</h2><p>{text}</p></body></html>"
                
                part1 = MIMEText(text, "plain")
                part2 = MIMEText(html, "html")
                message.attach(part1)
                message.attach(part2)
                
                server.send_message(message)
                print(f"   ✅ Email de prueba enviado a {test_email}")
                print("   Revisa tu bandeja de entrada (y spam)")
            
            return True
            
    except smtplib.SMTPAuthenticationError as e:
        print(f"   ❌ Error de autenticación: {e}")
        print()
        print("💡 Posibles soluciones:")
        print("   - Verifica que el usuario y contraseña sean correctos")
        print("   - Para Gmail, asegúrate de usar una 'Contraseña de aplicación'")
        print("   - Verifica que la verificación en 2 pasos esté activada (Gmail)")
        return False
        
    except smtplib.SMTPConnectError as e:
        print(f"   ❌ Error de conexión: {e}")
        print()
        print("💡 Posibles soluciones:")
        print("   - Verifica que SMTP_HOST y SMTP_PORT sean correctos")
        print("   - Verifica tu conexión a internet")
        print("   - Verifica que tu firewall no bloquee la conexión")
        return False
        
    except Exception as e:
        print(f"   ❌ Error: {e}")
        print()
        print("💡 Revisa la configuración SMTP en el archivo .env")
        return False

if __name__ == "__main__":
    try:
        test_smtp()
    except KeyboardInterrupt:
        print("\n\nOperación cancelada por el usuario")
    except Exception as e:
        print(f"\n❌ Error inesperado: {e}")
        import traceback
        traceback.print_exc()

