# 📧 Configuración de Email para BarberHome

## 🎯 Configuración Rápida

Para que los emails se envíen correctamente (incluyendo códigos de recuperación de contraseña), necesitas configurar SMTP en el archivo `.env`.

## 📝 Opción 1: Gmail (Recomendado para Desarrollo)

### Paso 1: Crear una Contraseña de Aplicación

1. Ve a tu cuenta de Google: https://myaccount.google.com/
2. Activa la verificación en 2 pasos si no la tienes activada
3. Ve a "Seguridad" → "Contraseñas de aplicaciones"
4. Selecciona "Correo" y "Otro (nombre personalizado)"
5. Escribe "BarberHome" y genera la contraseña
6. Copia la contraseña de 16 caracteres generada

### Paso 2: Configurar en .env

Crea o edita el archivo `backend/.env`:

```env
SMTP_HOST=smtp.gmail.com
SMTP_PORT=587
SMTP_USERNAME=tu_email@gmail.com
SMTP_PASSWORD=tu_contraseña_de_aplicación_de_16_caracteres
SMTP_TLS=true
```

### Paso 3: Reiniciar el Backend

Reinicia el servidor backend para que cargue la nueva configuración.

---

## 📝 Opción 2: Outlook/Hotmail

```env
SMTP_HOST=smtp-mail.outlook.com
SMTP_PORT=587
SMTP_USERNAME=tu_email@outlook.com
SMTP_PASSWORD=tu_contraseña
SMTP_TLS=true
```

---

## 📝 Opción 3: Mailtrap (Para Pruebas)

Mailtrap es un servicio gratuito para probar emails sin enviarlos realmente:

1. Regístrate en https://mailtrap.io/
2. Crea un inbox de prueba
3. Copia las credenciales SMTP

```env
SMTP_HOST=sandbox.smtp.mailtrap.io
SMTP_PORT=2525
SMTP_USERNAME=tu_username_de_mailtrap
SMTP_PASSWORD=tu_password_de_mailtrap
SMTP_TLS=false
```

---

## 📝 Opción 4: SendGrid (Para Producción)

1. Regístrate en https://sendgrid.com/
2. Crea una API Key
3. Configura:

```env
SMTP_HOST=smtp.sendgrid.net
SMTP_PORT=587
SMTP_USERNAME=apikey
SMTP_PASSWORD=tu_api_key_de_sendgrid
SMTP_TLS=true
```

---

## 🔍 Verificar Configuración

Después de configurar, cuando solicites un código de recuperación de contraseña:

- ✅ **Si SMTP está configurado correctamente**: El email se enviará al correo del usuario
- ⚠️ **Si SMTP no está configurado**: El código se mostrará en la terminal del backend

---

## 🐛 Solución de Problemas

### Error: "Authentication failed"
- Verifica que la contraseña sea correcta
- Para Gmail, asegúrate de usar una "Contraseña de aplicación", no tu contraseña normal
- Verifica que la verificación en 2 pasos esté activada (requerido para Gmail)

### Error: "Connection refused"
- Verifica que el puerto sea correcto (587 para TLS, 465 para SSL)
- Verifica que tu firewall no bloquee la conexión
- Prueba con `SMTP_TLS=false` si usas el puerto 465

### Error: "Timeout"
- Verifica tu conexión a internet
- Algunos proveedores bloquean el puerto 587, prueba con 465 y SSL

---

## 📋 Ejemplo de Archivo .env Completo

```env
# Entorno
ENVIRONMENT=development
DEBUG=true

# Base de datos
DATABASE_URL=postgresql://barberhome:barberhome123@localhost:5432/barberhome

# Email (Gmail)
SMTP_HOST=smtp.gmail.com
SMTP_PORT=587
SMTP_USERNAME=tu_email@gmail.com
SMTP_PASSWORD=abcd efgh ijkl mnop
SMTP_TLS=true

# JWT
SECRET_KEY=tu-secret-key-aqui
```

---

## ✅ Verificación

Para verificar que todo funciona:

1. Configura SMTP en `.env`
2. Reinicia el backend
3. Solicita un código de recuperación de contraseña desde el frontend
4. Revisa tu correo electrónico (y la carpeta de spam)
5. Si no recibes el email, revisa los logs del backend para ver el error

---

**Nota**: En desarrollo, si SMTP no está configurado, el código se mostrará en la terminal como respaldo, pero es recomendable configurar SMTP para probar el flujo completo.

