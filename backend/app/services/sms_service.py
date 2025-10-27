from twilio.rest import Client
from twilio.base.exceptions import TwilioException
from app.core.config import settings
from app.core.exceptions import SMSError
import logging

logger = logging.getLogger(__name__)


class SMSService:
    """Servicio para envío de SMS"""
    
    def __init__(self):
        self.client = None
        if settings.TWILIO_ACCOUNT_SID and settings.TWILIO_AUTH_TOKEN:
            try:
                self.client = Client(
                    settings.TWILIO_ACCOUNT_SID,
                    settings.TWILIO_AUTH_TOKEN
                )
                logger.info("✅ Cliente Twilio inicializado")
            except Exception as e:
                logger.error(f"❌ Error inicializando Twilio: {e}")
    
    async def send_otp(self, phone: str, code: str) -> bool:
        """Enviar código OTP por SMS"""
        if not self.client:
            logger.warning("Cliente Twilio no disponible, simulando envío")
            return True
        
        message = f"Tu código de verificación BarberHome es: {code}. Válido por 10 minutos."
        
        try:
            message_obj = self.client.messages.create(
                body=message,
                from_=settings.TWILIO_PHONE_NUMBER,
                to=phone
            )
            logger.info(f"SMS OTP enviado a {phone}: {message_obj.sid}")
            return True
        except TwilioException as e:
            logger.error(f"Error enviando SMS OTP: {e}")
            raise SMSError(f"Error enviando SMS: {e}")
    
    async def send_points_notification(self, phone: str, amount: float, action: str) -> bool:
        """Enviar notificación de puntos por SMS"""
        if not self.client:
            logger.warning("Cliente Twilio no disponible, simulando envío")
            return True
        
        message = f"BarberHome: {action}. Cantidad: {amount} puntos. Gracias por usar nuestros servicios."
        
        try:
            message_obj = self.client.messages.create(
                body=message,
                from_=settings.TWILIO_PHONE_NUMBER,
                to=phone
            )
            logger.info(f"SMS notificación enviado a {phone}: {message_obj.sid}")
            return True
        except TwilioException as e:
            logger.error(f"Error enviando SMS notificación: {e}")
            raise SMSError(f"Error enviando SMS: {e}")
    
    async def send_order_confirmation(self, phone: str, order_id: str) -> bool:
        """Enviar confirmación de pedido por SMS"""
        if not self.client:
            logger.warning("Cliente Twilio no disponible, simulando envío")
            return True
        
        message = f"BarberHome: Tu pedido #{order_id} ha sido confirmado. Te notificaremos cuando esté listo."
        
        try:
            message_obj = self.client.messages.create(
                body=message,
                from_=settings.TWILIO_PHONE_NUMBER,
                to=phone
            )
            logger.info(f"SMS confirmación enviado a {phone}: {message_obj.sid}")
            return True
        except TwilioException as e:
            logger.error(f"Error enviando SMS confirmación: {e}")
            raise SMSError(f"Error enviando SMS: {e}")
    
    async def send_pqrs_notification(self, phone: str, pqrs_id: str) -> bool:
        """Enviar notificación de PQRS por SMS"""
        if not self.client:
            logger.warning("Cliente Twilio no disponible, simulando envío")
            return True
        
        message = f"BarberHome: Hemos recibido tu PQRS #{pqrs_id}. Te responderemos pronto."
        
        try:
            message_obj = self.client.messages.create(
                body=message,
                from_=settings.TWILIO_PHONE_NUMBER,
                to=phone
            )
            logger.info(f"SMS PQRS enviado a {phone}: {message_obj.sid}")
            return True
        except TwilioException as e:
            logger.error(f"Error enviando SMS PQRS: {e}")
            raise SMSError(f"Error enviando SMS: {e}")


# Instancia global del servicio
sms_service = SMSService()



