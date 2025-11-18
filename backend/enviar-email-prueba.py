"""
Script para enviar un email de prueba
"""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent))

from app.core.config import settings
import smtplib
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart

def enviar_email_prueba(destino):
    """Enviar email de prueba"""
    print("=" * 70)
    print("  Enviando Email de Prueba")
    print("=" * 70)
    print()
    print(f"📧 Enviando a: {destino}")
    print()
    
    try:
        message = MIMEMultipart("alternative")
        message["Subject"] = "Prueba de Email - BarberHome"
        message["From"] = settings.SMTP_USERNAME
        message["To"] = destino
        
        text = "Este es un email de prueba de BarberHome. Si recibes esto, SMTP está funcionando correctamente."
        html = f"""
        <html>
        <body>
            <h2>Prueba de Email - BarberHome</h2>
            <p>Este es un email de prueba de BarberHome.</p>
            <p>Si recibes esto, SMTP está funcionando correctamente.</p>
            <p>Ahora los usuarios recibirán los códigos de recuperación de contraseña por email.</p>
        </body>
        </html>
        """
        
        part1 = MIMEText(text, "plain")
        part2 = MIMEText(html, "html")
        message.attach(part1)
        message.attach(part2)
        
        with smtplib.SMTP(settings.SMTP_HOST, settings.SMTP_PORT) as server:
            server.starttls()
            server.login(settings.SMTP_USERNAME, settings.SMTP_PASSWORD)
            server.send_message(message)
        
        print("✅ Email de prueba enviado exitosamente!")
        print()
        print(f"📬 Revisa tu bandeja de entrada en: {destino}")
        print("   (También revisa la carpeta de spam)")
        print()
        return True
        
    except Exception as e:
        print(f"❌ Error enviando email: {e}")
        print()
        return False

if __name__ == "__main__":
    import sys
    if len(sys.argv) > 1:
        destino = sys.argv[1]
    else:
        destino = input("Email de destino: ")
    
    enviar_email_prueba(destino)

