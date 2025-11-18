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
    
    async def send_points_notification(
        self, 
        phone: str, 
        amount: float, 
        action: str, 
        current_balance: float = None,
        description: str = None
    ) -> bool:
        """Enviar notificación de puntos por SMS con información detallada"""
        
        # Construir mensaje mejorado y profesional
        message_parts = ["BarberHome"]
        
        # Agregar acción con formato claro
        if "acreditados" in action.lower() or "ganados" in action.lower() or "escanear" in action.lower():
            message_parts.append(f"Se acreditaron {amount:.0f} puntos a tu cuenta.")
        elif "redimidos" in action.lower() or "canjeados" in action.lower():
            message_parts.append(f"Se redimieron {amount:.0f} puntos de tu cuenta.")
        else:
            message_parts.append(f"{action}: {amount:.0f} puntos.")
        
        # Agregar descripción si está disponible (limitada a 50 caracteres para SMS)
        if description:
            desc_short = description[:50] + "..." if len(description) > 50 else description
            message_parts.append(f"Detalle: {desc_short}")
        
        # Agregar saldo actual si está disponible
        if current_balance is not None:
            message_parts.append(f"Saldo actual: {current_balance:.0f} puntos")
        
        message_parts.append("Gracias por usar BarberHome!")
        
        message = "\n".join(message_parts)
        
        # Si no hay cliente Twilio, mostrar en consola (modo desarrollo)
        if not self.client:
            logger.warning("=" * 70)
            logger.warning("⚠️  Cliente Twilio no disponible - MODO DESARROLLO")
            logger.warning("=" * 70)
            logger.info(f"📱 SMS que se enviaría a {phone}:")
            logger.info("")
            for line in message_parts:
                logger.info(f"   {line}")
            logger.info("")
            logger.warning("=" * 70)
            return True
        
        try:
            message_obj = self.client.messages.create(
                body=message,
                from_=settings.TWILIO_PHONE_NUMBER,
                to=phone
            )
            logger.info(f"✅ SMS notificación enviado a {phone}: {message_obj.sid}")
            logger.debug(f"   Mensaje: {message}")
            return True
        except TwilioException as e:
            logger.error(f"❌ Error enviando SMS notificación: {e}")
            raise SMSError(f"Error enviando SMS: {e}")
    
    async def send_order_confirmation(
        self, 
        phone: str, 
        order_id: str,
        total_points: float = None,
        new_balance: float = None
    ) -> bool:
        """Enviar confirmación de pedido por SMS con información detallada"""
        
        # Construir mensaje mejorado
        message_parts = ["BarberHome"]
        # Formatear order_id (puede ser UUID completo o corto)
        order_id_short = order_id[:8].upper() if len(order_id) > 8 else order_id.upper()
        message_parts.append(f"¡Tu pedido #{order_id_short} ha sido confirmado!")
        
        if total_points:
            message_parts.append(f"Puntos redimidos: {total_points:.0f}")
        
        if new_balance is not None:
            message_parts.append(f"Saldo actual: {new_balance:.0f} puntos")
        
        message_parts.append("Te notificaremos cuando esté listo para recoger.")
        message_parts.append("Gracias por tu compra!")
        
        message = "\n".join(message_parts)
        
        # Si no hay cliente Twilio, mostrar en consola (modo desarrollo)
        if not self.client:
            logger.warning("=" * 70)
            logger.warning("⚠️  Cliente Twilio no disponible - MODO DESARROLLO")
            logger.warning("=" * 70)
            logger.info(f"📱 SMS de confirmación de pedido que se enviaría a {phone}:")
            logger.info("")
            for line in message_parts:
                logger.info(f"   {line}")
            logger.info("")
            logger.warning("=" * 70)
            return True
        
        try:
            message_obj = self.client.messages.create(
                body=message,
                from_=settings.TWILIO_PHONE_NUMBER,
                to=phone
            )
            logger.info(f"✅ SMS confirmación de pedido enviado a {phone}: {message_obj.sid}")
            logger.debug(f"   Mensaje: {message}")
            return True
        except TwilioException as e:
            logger.error(f"❌ Error enviando SMS confirmación: {e}")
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



