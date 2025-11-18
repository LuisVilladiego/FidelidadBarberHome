# 📧 Configuración Rápida de SMTP

## 🚀 Opción 1: Script Automático (Recomendado)

Ejecuta el script de configuración interactiva:

```powershell
cd backend
.\configurar-smtp.ps1
```

El script te guiará paso a paso para configurar SMTP.

---

## 📝 Opción 2: Configuración Manual

### Paso 1: Crear archivo .env

Crea un archivo llamado `.env` en la carpeta `backend/` con el siguiente contenido:

### Para Gmail:

```env
SMTP_HOST=smtp.gmail.com
SMTP_PORT=587
SMTP_USERNAME=tu_email@gmail.com
SMTP_PASSWORD=tu_contraseña_de_aplicación
SMTP_TLS=true
```

**⚠️ IMPORTANTE para Gmail:**
- Necesitas crear una "Contraseña de aplicación" (no tu contraseña normal)
- Ve a: https://myaccount.google.com/apppasswords
- O sigue: https://support.google.com/accounts/answer/185833
- Selecciona "Correo" y genera la contraseña de 16 caracteres

### Para Outlook/Hotmail:

```env
SMTP_HOST=smtp-mail.outlook.com
SMTP_PORT=587
SMTP_USERNAME=tu_email@outlook.com
SMTP_PASSWORD=tu_contraseña
SMTP_TLS=true
```

### Para Mailtrap (Pruebas):

```env
SMTP_HOST=sandbox.smtp.mailtrap.io
SMTP_PORT=2525
SMTP_USERNAME=tu_username_de_mailtrap
SMTP_PASSWORD=tu_password_de_mailtrap
SMTP_TLS=false
```

---

## ✅ Paso 2: Reiniciar el Backend

Después de configurar el archivo `.env`, reinicia el servidor backend:

```powershell
# Detén el servidor (Ctrl+C)
# Luego inícialo nuevamente:
cd backend
.\venv\Scripts\Activate.ps1
python main.py
```

---

## 🔍 Verificar Configuración

Al iniciar el backend, deberías ver uno de estos mensajes:

- ✅ **Si está configurado correctamente:**
  ```
  ✅ Servicio de email configurado
  ```

- ⚠️ **Si no está configurado:**
  ```
  ⚠️  SMTP no configurado. Los emails se mostrarán en la consola (modo desarrollo)
  ```

---

## 🧪 Probar el Envío

1. Ve al frontend: http://localhost:3000
2. Haz clic en "¿Olvidaste tu contraseña?"
3. Ingresa un email registrado
4. Revisa tu correo electrónico (y la carpeta de spam)

Si SMTP está configurado correctamente, recibirás el email. Si no, el código aparecerá en la terminal del backend.

---

## 🐛 Solución de Problemas

### Error: "Authentication failed"
- **Gmail**: Asegúrate de usar una "Contraseña de aplicación", no tu contraseña normal
- Verifica que la verificación en 2 pasos esté activada (requerido para Gmail)
- Verifica que el usuario y contraseña sean correctos

### Error: "Connection refused" o "Timeout"
- Verifica que el puerto sea correcto (587 para TLS, 465 para SSL)
- Verifica que tu firewall no bloquee la conexión
- Prueba con `SMTP_TLS=false` si usas el puerto 465

### No recibo el email
- Revisa la carpeta de spam
- Verifica los logs del backend para ver errores
- Asegúrate de que el email esté registrado en el sistema

---

## 📋 Ejemplo Completo de .env

```env
# Entorno
ENVIRONMENT=development
DEBUG=true

# Base de datos
DATABASE_URL=postgresql://barberhome:barberhome123@localhost:5432/barberhome

# Redis
REDIS_URL=redis://localhost:6379/0

# JWT
SECRET_KEY=tu-secret-key-aqui

# Email (Gmail)
SMTP_HOST=smtp.gmail.com
SMTP_PORT=587
SMTP_USERNAME=tu_email@gmail.com
SMTP_PASSWORD=abcd efgh ijkl mnop
SMTP_TLS=true
```

---

**Nota**: El archivo `.env` no debe subirse a Git (ya está en .gitignore). Mantén tus credenciales seguras.

