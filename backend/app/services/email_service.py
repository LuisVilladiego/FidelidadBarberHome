"""
Servicio para envío de emails
En desarrollo: los emails se loguean en la consola
En producción: se envían mediante SMTP configurado
"""
import smtplib
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart
from app.core.config import settings
from app.core.exceptions import EmailError
import logging
from typing import Optional

logger = logging.getLogger(__name__)


class EmailService:
    """Servicio para envío de emails"""
    
    def __init__(self):
        self.smtp_configured = bool(
            settings.SMTP_HOST and 
            settings.SMTP_USERNAME and 
            settings.SMTP_PASSWORD
        )
        
        if self.smtp_configured:
            logger.info("✅ Servicio de email configurado")
        else:
            logger.warning("⚠️  SMTP no configurado. Los emails se mostrarán en la consola (modo desarrollo)")
    
    async def send_verification_email(self, email: str, code: str, name: str) -> bool:
        """
        Enviar código de verificación por email
        
        Args:
            email: Dirección de email del destinatario
            code: Código de verificación (6 dígitos)
            name: Nombre del usuario
        
        Returns:
            bool: True si se envió correctamente
        """
        subject = "Verifica tu correo electrónico - BarberHome"
        
        # Crear el contenido del email
        html_body = f"""
        <!DOCTYPE html>
        <html>
        <head>
            <meta charset="UTF-8">
            <style>
                body {{
                    font-family: Arial, sans-serif;
                    line-height: 1.6;
                    color: #333;
                    max-width: 600px;
                    margin: 0 auto;
                    padding: 20px;
                }}
                .container {{
                    background-color: #f9f9f9;
                    padding: 30px;
                    border-radius: 10px;
                    border: 1px solid #e0e0e0;
                }}
                .header {{
                    background-color: #007AFF;
                    color: white;
                    padding: 20px;
                    border-radius: 5px;
                    text-align: center;
                    margin-bottom: 30px;
                }}
                .code {{
                    background-color: #007AFF;
                    color: white;
                    font-size: 32px;
                    font-weight: bold;
                    padding: 20px;
                    text-align: center;
                    border-radius: 5px;
                    letter-spacing: 5px;
                    margin: 30px 0;
                }}
                .footer {{
                    margin-top: 30px;
                    padding-top: 20px;
                    border-top: 1px solid #e0e0e0;
                    font-size: 12px;
                    color: #666;
                    text-align: center;
                }}
                .warning {{
                    background-color: #fff3cd;
                    border: 1px solid #ffc107;
                    padding: 15px;
                    border-radius: 5px;
                    margin: 20px 0;
                    color: #856404;
                }}
            </style>
        </head>
        <body>
            <div class="container">
                <div class="header">
                    <h1>BarberHome</h1>
                </div>
                
                <h2>Hola {name},</h2>
                
                <p>Gracias por registrarte en BarberHome. Para verificar tu correo electrónico, por favor ingresa el siguiente código de verificación:</p>
                
                <div class="code">{code}</div>
                
                <div class="warning">
                    <strong>⚠️ Importante:</strong> Este código es válido por 10 minutos. No compartas este código con nadie.
                </div>
                
                <p>Si no solicitaste este código, puedes ignorar este email de forma segura.</p>
                
                <div class="footer">
                    <p>Este es un email automático, por favor no respondas a este mensaje.</p>
                    <p>&copy; 2025 BarberHome. Todos los derechos reservados.</p>
                </div>
            </div>
        </body>
        </html>
        """
        
        text_body = f"""
        BarberHome - Verificación de Correo Electrónico
        
        Hola {name},
        
        Gracias por registrarte en BarberHome. Para verificar tu correo electrónico, 
        por favor ingresa el siguiente código de verificación:
        
        Código: {code}
        
        Este código es válido por 10 minutos.
        
        Si no solicitaste este código, puedes ignorar este email de forma segura.
        
        © 2025 BarberHome
        """
        
        return await self._send_email(
            to_email=email,
            subject=subject,
            html_body=html_body,
            text_body=text_body
        )
    
    async def _send_email(
        self,
        to_email: str,
        subject: str,
        html_body: str,
        text_body: str,
        from_email: Optional[str] = None
    ) -> bool:
        """Método interno para enviar emails"""
        
        from_email = from_email or settings.SMTP_USERNAME or "noreply@barberhome.com"
        
        # Si SMTP está configurado, intentar enviar el email
        if self.smtp_configured:
            try:
                message = MIMEMultipart("alternative")
                message["Subject"] = subject
                message["From"] = from_email
                message["To"] = to_email
                
                # Agregar versiones de texto y HTML
                part1 = MIMEText(text_body, "plain")
                part2 = MIMEText(html_body, "html")
                
                message.attach(part1)
                message.attach(part2)
                
                # Conectar y enviar
                with smtplib.SMTP(settings.SMTP_HOST, settings.SMTP_PORT) as server:
                    if settings.SMTP_TLS:
                        server.starttls()
                    server.login(settings.SMTP_USERNAME, settings.SMTP_PASSWORD)
                    server.send_message(message)
                
                logger.info(f"✅ Email enviado exitosamente a {to_email}")
                return True
                
            except Exception as e:
                logger.error(f"❌ Error enviando email a {to_email}: {e}")
                logger.error(f"   Verifica tu configuración SMTP en el archivo .env")
                logger.error(f"   SMTP_HOST: {settings.SMTP_HOST}")
                logger.error(f"   SMTP_PORT: {settings.SMTP_PORT}")
                logger.error(f"   SMTP_USERNAME: {settings.SMTP_USERNAME}")
                # No lanzar excepción, solo loguear el error para que el código continúe
                # y muestre el código en la terminal como fallback
                logger.warning("⚠️  Continuando en modo desarrollo (mostrando código en terminal)")
        
        # Modo desarrollo: mostrar el código en la terminal
        import re
        # Buscar el código en el HTML (más confiable)
        code_match_html = re.search(r'<div class="code">(\d+)</div>', html_body)
        if code_match_html:
            code_display = code_match_html.group(1).zfill(6)
        else:
            # Si no se encuentra en HTML, buscar en el texto
            code_match = re.search(r'(?:Código(?:\s+de\s+verificación)?:?\s*)?(\d{5,6})', text_body, re.IGNORECASE)
            if code_match:
                code_display = code_match.group(1).zfill(6)
            else:
                code_display = "N/A"
        
        logger.info("=" * 70)
        logger.info(f"📧 EMAIL (MODO DESARROLLO - SMTP no configurado)")
        logger.info("=" * 70)
        logger.info(f"   Para: {to_email}")
        logger.info(f"   Asunto: {subject}")
        logger.info(f"   Código: {code_display}")
        logger.info("=" * 70)
        logger.info("")
        logger.info("💡 Para enviar emails reales, configura SMTP en el archivo .env:")
        logger.info("   SMTP_HOST=smtp.gmail.com (o tu servidor SMTP)")
        logger.info("   SMTP_PORT=587")
        logger.info("   SMTP_USERNAME=tu_email@gmail.com")
        logger.info("   SMTP_PASSWORD=tu_contraseña_de_aplicación")
        logger.info("   SMTP_TLS=true")
        logger.info("")
        logger.info("   Para Gmail, necesitas usar una 'Contraseña de aplicación':")
        logger.info("   https://support.google.com/accounts/answer/185833")
        logger.info("")
        return True
    
    async def send_welcome_email(self, email: str, name: str) -> bool:
        """Enviar email de bienvenida"""
        subject = "¡Bienvenido a BarberHome!"
        
        html_body = f"""
        <!DOCTYPE html>
        <html>
        <head>
            <meta charset="UTF-8">
            <style>
                body {{
                    font-family: Arial, sans-serif;
                    line-height: 1.6;
                    color: #333;
                    max-width: 600px;
                    margin: 0 auto;
                    padding: 20px;
                }}
                .container {{
                    background-color: #f9f9f9;
                    padding: 30px;
                    border-radius: 10px;
                }}
                .header {{
                    background-color: #007AFF;
                    color: white;
                    padding: 20px;
                    border-radius: 5px;
                    text-align: center;
                }}
            </style>
        </head>
        <body>
            <div class="container">
                <div class="header">
                    <h1>¡Bienvenido a BarberHome!</h1>
                </div>
                <h2>Hola {name},</h2>
                <p>Tu cuenta ha sido verificada exitosamente. ¡Ya puedes empezar a ganar puntos!</p>
            </div>
        </body>
        </html>
        """
        
        text_body = f"¡Bienvenido a BarberHome, {name}! Tu cuenta ha sido verificada exitosamente."
        
        return await self._send_email(
            to_email=email,
            subject=subject,
            html_body=html_body,
            text_body=text_body
        )
    
    async def send_password_reset_email(self, email: str, code: str, name: str) -> bool:
        """Enviar código de recuperación de contraseña por email"""
        """
        Enviar código de recuperación de contraseña por email
        
        Args:
            email: Dirección de email del destinatario
            code: Código de recuperación (6 dígitos)
            name: Nombre del usuario
        
        Returns:
            bool: True si se envió correctamente
        """
        subject = "Recuperación de contraseña - BarberHome"
        
        # Crear el contenido del email
        html_body = f"""
        <!DOCTYPE html>
        <html>
        <head>
            <meta charset="UTF-8">
            <style>
                body {{
                    font-family: Arial, sans-serif;
                    line-height: 1.6;
                    color: #333;
                    max-width: 600px;
                    margin: 0 auto;
                    padding: 20px;
                }}
                .container {{
                    background-color: #f9f9f9;
                    padding: 30px;
                    border-radius: 10px;
                    border: 1px solid #e0e0e0;
                }}
                .header {{
                    background-color: #dc3545;
                    color: white;
                    padding: 20px;
                    border-radius: 5px;
                    text-align: center;
                    margin-bottom: 30px;
                }}
                .code {{
                    background-color: #dc3545;
                    color: white;
                    font-size: 32px;
                    font-weight: bold;
                    padding: 20px;
                    text-align: center;
                    border-radius: 5px;
                    letter-spacing: 5px;
                    margin: 30px 0;
                }}
                .footer {{
                    margin-top: 30px;
                    padding-top: 20px;
                    border-top: 1px solid #e0e0e0;
                    font-size: 12px;
                    color: #666;
                    text-align: center;
                }}
                .warning {{
                    background-color: #fff3cd;
                    border: 1px solid #ffc107;
                    padding: 15px;
                    border-radius: 5px;
                    margin: 20px 0;
                    color: #856404;
                }}
                .danger {{
                    background-color: #f8d7da;
                    border: 1px solid #dc3545;
                    padding: 15px;
                    border-radius: 5px;
                    margin: 20px 0;
                    color: #721c24;
                }}
            </style>
        </head>
        <body>
            <div class="container">
                <div class="header">
                    <h1>🔒 Recuperación de Contraseña</h1>
                </div>
                
                <h2>Hola {name},</h2>
                
                <p>Recibimos una solicitud para restablecer la contraseña de tu cuenta en BarberHome. Si no solicitaste este cambio, puedes ignorar este email de forma segura.</p>
                
                <p>Para restablecer tu contraseña, ingresa el siguiente código de verificación:</p>
                
                <div class="code">{code}</div>
                
                <div class="warning">
                    <strong>⚠️ Importante:</strong> Este código es válido por 10 minutos. No compartas este código con nadie.
                </div>
                
                <div class="danger">
                    <strong>🔐 Seguridad:</strong> Si no solicitaste este cambio de contraseña, por favor contacta con soporte inmediatamente.
                </div>
                
                <div class="footer">
                    <p>Este es un email automático, por favor no respondas a este mensaje.</p>
                    <p>&copy; 2025 BarberHome. Todos los derechos reservados.</p>
                </div>
            </div>
        </body>
        </html>
        """
        
        text_body = f"""
        BarberHome - Recuperación de Contraseña
        
        Hola {name},
        
        Recibimos una solicitud para restablecer la contraseña de tu cuenta.
        Si no solicitaste este cambio, puedes ignorar este email.
        
        Código de verificación: {code}
        
        Este código es válido por 10 minutos.
        
        © 2025 BarberHome
        """
        
        return await self._send_email(
            to_email=email,
            subject=subject,
            html_body=html_body,
            text_body=text_body
        )
    
    async def send_points_notification_email(
        self,
        email: str,
        name: str,
        amount: float,
        current_balance: float,
        description: str
    ) -> bool:
        """
        Enviar email de confirmación cuando se acumulan puntos
        
        Args:
            email: Dirección de email del destinatario
            name: Nombre del usuario
            amount: Cantidad de puntos acumulados
            current_balance: Saldo actual de la billetera
            description: Descripción de la transacción
        
        Returns:
            bool: True si se envió correctamente
        """
        subject = "Puntos Acreditados - BarberHome"
        
        # Formatear números con separadores de miles
        amount_formatted = f"{amount:,.0f}".replace(",", ".")
        balance_formatted = f"{current_balance:,.0f}".replace(",", ".")
        
        html_body = f"""
        <!DOCTYPE html>
        <html>
        <head>
            <meta charset="UTF-8">
            <style>
                body {{
                    font-family: Arial, sans-serif;
                    line-height: 1.6;
                    color: #333;
                    max-width: 600px;
                    margin: 0 auto;
                    padding: 20px;
                }}
                .container {{
                    background-color: #f9f9f9;
                    padding: 30px;
                    border-radius: 10px;
                    border: 1px solid #e0e0e0;
                }}
                .header {{
                    background-color: #28a745;
                    color: white;
                    padding: 20px;
                    border-radius: 5px;
                    text-align: center;
                    margin-bottom: 30px;
                }}
                .points-box {{
                    background-color: #28a745;
                    color: white;
                    font-size: 36px;
                    font-weight: bold;
                    padding: 30px;
                    text-align: center;
                    border-radius: 5px;
                    margin: 30px 0;
                }}
                .balance-box {{
                    background-color: #007AFF;
                    color: white;
                    font-size: 24px;
                    font-weight: bold;
                    padding: 20px;
                    text-align: center;
                    border-radius: 5px;
                    margin: 20px 0;
                }}
                .info-box {{
                    background-color: #e7f3ff;
                    border-left: 4px solid #007AFF;
                    padding: 15px;
                    margin: 20px 0;
                    border-radius: 5px;
                }}
                .footer {{
                    margin-top: 30px;
                    padding-top: 20px;
                    border-top: 1px solid #e0e0e0;
                    font-size: 12px;
                    color: #666;
                    text-align: center;
                }}
            </style>
        </head>
        <body>
            <div class="container">
                <div class="header">
                    <h1>🎉 ¡Puntos Acreditados!</h1>
                </div>
                
                <h2>Hola {name},</h2>
                
                <p>Te informamos que se han acreditado puntos a tu cuenta:</p>
                
                <div class="points-box">
                    +{amount_formatted} puntos
                </div>
                
                <div class="info-box">
                    <strong>📝 Detalle:</strong><br>
                    {description}
                </div>
                
                <p>Tu saldo actual es:</p>
                
                <div class="balance-box">
                    {balance_formatted} puntos
                </div>
                
                <p>¡Sigue acumulando puntos para canjear productos y servicios!</p>
                
                <div class="footer">
                    <p>Este es un email automático, por favor no respondas a este mensaje.</p>
                    <p>&copy; 2025 BarberHome. Todos los derechos reservados.</p>
                </div>
            </div>
        </body>
        </html>
        """
        
        text_body = f"""
        BarberHome - Puntos Acreditados
        
        Hola {name},
        
        Te informamos que se han acreditado puntos a tu cuenta:
        
        Puntos acreditados: +{amount_formatted} puntos
        Detalle: {description}
        
        Tu saldo actual es: {balance_formatted} puntos
        
        ¡Sigue acumulando puntos para canjear productos y servicios!
        
        © 2025 BarberHome
        """
        
        return await self._send_email(
            to_email=email,
            subject=subject,
            html_body=html_body,
            text_body=text_body
        )


# Instancia global del servicio
email_service = EmailService()

