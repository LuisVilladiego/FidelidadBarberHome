# 📧 Configuración de Email para Pruebas de Usuarios

## 🎯 Objetivo

Configurar el sistema para que los usuarios reciban emails reales con los códigos de recuperación de contraseña, no solo verlos en la terminal.

---

## 🚀 Método Rápido (Recomendado)

### Ejecuta el Asistente de Configuración

Abre PowerShell en la carpeta `backend` y ejecuta:

```powershell
cd C:\xampp\htdocs\SoftwareWebBarberHome\backend
.\configurar-email-usuario.ps1
```

El asistente te guiará paso a paso.

---

## 📝 Método Manual

### Paso 1: Crear Contraseña de Aplicación en Google

1. **Abre tu navegador** y ve a:
   - https://myaccount.google.com/apppasswords

2. **Si te pide activar la verificación en 2 pasos**, actívala primero

3. **En "Contraseñas de aplicaciones"**:
   - Selecciona **"Correo"**
   - Selecciona **"Otro (nombre personalizado)"**
   - Escribe: **BarberHome**
   - Haz clic en **"Generar"**

4. **Copia la contraseña de 16 caracteres** que aparece
   - Formato: `abcd efgh ijkl mnop`
   - ⚠️ **IMPORTANTE**: Esta es la contraseña que usarás, NO tu contraseña normal de Gmail

---

### Paso 2: Editar el Archivo .env

1. **Abre el archivo .env**:
   ```powershell
   cd C:\xampp\htdocs\SoftwareWebBarberHome\backend
   notepad .env
   ```

2. **Busca estas líneas**:
   ```env
   SMTP_USERNAME=tu_email@gmail.com
   SMTP_PASSWORD=tu_contraseña_de_aplicación
   ```

3. **Reemplázalas con tus datos reales**:
   ```env
   SMTP_USERNAME=tu_email_real@gmail.com
   SMTP_PASSWORD=abcd efgh ijkl mnop
   ```
   
   Donde:
   - `tu_email_real@gmail.com` = Tu email de Gmail real
   - `abcd efgh ijkl mnop` = La contraseña de aplicación que copiaste

4. **Guarda el archivo**: Presiona `Ctrl + S`

---

### Paso 3: Reiniciar el Backend

1. **Detén el servidor** si está corriendo (presiona `Ctrl + C`)

2. **Inicia el servidor de nuevo**:
   ```powershell
   cd C:\xampp\htdocs\SoftwareWebBarberHome\backend
   .\venv\Scripts\Activate.ps1
   python main.py
   ```

3. **Verifica que veas este mensaje**:
   ```
   ✅ Servicio de email configurado
   ```

---

### Paso 4: Probar

1. **Ve al frontend**: http://localhost:3000

2. **Haz clic en "¿Olvidaste tu contraseña?"**

3. **Ingresa un email registrado**

4. **Revisa tu correo electrónico** (y la carpeta de spam)

5. **Deberías recibir el email** con el código de recuperación

---

## ✅ Verificación

### Si está configurado correctamente:

Al iniciar el backend verás:
```
✅ Servicio de email configurado
```

Y cuando solicites un código de recuperación:
- ✅ Recibirás el email en tu correo
- ✅ El código aparecerá en el email
- ✅ NO aparecerá en la terminal (solo si hay error)

### Si NO está configurado:

Al iniciar el backend verás:
```
⚠️  SMTP no configurado. Los emails se mostrarán en la consola (modo desarrollo)
```

Y cuando solicites un código:
- ⚠️ El código aparecerá en la terminal del backend
- ❌ NO recibirás el email

---

## 🧪 Probar la Configuración

Para verificar que SMTP funciona correctamente, ejecuta:

```powershell
cd C:\xampp\htdocs\SoftwareWebBarberHome\backend
python test-smtp.py
```

Este script:
- ✅ Verifica que SMTP esté configurado
- ✅ Prueba la conexión
- ✅ Prueba la autenticación
- ✅ Opcionalmente envía un email de prueba

---

## 🐛 Solución de Problemas

### No recibo el email

1. **Revisa la carpeta de spam** en tu correo
2. **Verifica los logs del backend** para ver errores
3. **Ejecuta** `python test-smtp.py` para diagnosticar

### Error: "Authentication failed"

- **Para Gmail**: Asegúrate de usar una "Contraseña de aplicación", NO tu contraseña normal
- Verifica que la verificación en 2 pasos esté activada
- Verifica que copiaste la contraseña correctamente (16 caracteres)

### Error: "Connection refused"

- Verifica tu conexión a internet
- Verifica que el puerto 587 no esté bloqueado por tu firewall
- Prueba con otro proveedor de email (Outlook, etc.)

---

## 📋 Resumen Rápido

1. ✅ Crea contraseña de aplicación en Google
2. ✅ Edita `backend/.env` con tus credenciales
3. ✅ Reinicia el backend
4. ✅ Verifica que veas "✅ Servicio de email configurado"
5. ✅ Prueba solicitando un código de recuperación

---

## 💡 Notas Importantes

- **NO uses tu contraseña normal de Gmail**, siempre usa una "Contraseña de aplicación"
- El archivo `.env` contiene información sensible, **NO lo subas a Git**
- Si cambias las credenciales, **siempre reinicia el backend**
- Los emails pueden tardar unos segundos en llegar

---

**Una vez configurado, los usuarios recibirán emails reales con los códigos de recuperación.**

