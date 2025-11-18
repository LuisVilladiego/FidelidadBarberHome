# 📝 Cómo Editar las Credenciales SMTP

## 🚀 Método Rápido (Recomendado)

### Opción 1: Desde la Terminal

Abre PowerShell en la carpeta `backend` y ejecuta:

```powershell
notepad .env
```

Esto abrirá el archivo `.env` en el Bloc de notas.

---

### Opción 2: Desde VS Code

Si tienes Visual Studio Code instalado:

```powershell
code .env
```

---

### Opción 3: Manualmente

1. Ve a la carpeta `backend` en el explorador de archivos
2. Haz clic derecho en el archivo `.env`
3. Selecciona "Abrir con" → "Bloc de notas" (o tu editor preferido)

---

## ✏️ Qué Editar

Una vez abierto el archivo, busca estas líneas y edítalas:

```env
# Email (SMTP) - CONFIGURA ESTOS VALORES
SMTP_HOST=smtp.gmail.com
SMTP_PORT=587
SMTP_USERNAME=tu_email@gmail.com          ← Cambia esto
SMTP_PASSWORD=tu_contraseña_de_aplicación  ← Cambia esto
SMTP_TLS=true
```

### Ejemplo con Gmail:

```env
SMTP_HOST=smtp.gmail.com
SMTP_PORT=587
SMTP_USERNAME=miemail@gmail.com
SMTP_PASSWORD=abcd efgh ijkl mnop
SMTP_TLS=true
```

**⚠️ IMPORTANTE para Gmail:**
- No uses tu contraseña normal de Gmail
- Debes crear una "Contraseña de aplicación"
- Ve a: https://myaccount.google.com/apppasswords
- Genera una contraseña de 16 caracteres

---

## 💾 Guardar los Cambios

1. **En Notepad**: Presiona `Ctrl + S` o ve a Archivo → Guardar
2. **En VS Code**: Presiona `Ctrl + S`
3. Cierra el editor

---

## ✅ Verificar los Cambios

Después de guardar, **reinicia el backend**:

1. Detén el servidor (presiona `Ctrl + C` en la terminal donde está corriendo)
2. Inícialo nuevamente:
   ```powershell
   cd backend
   .\venv\Scripts\Activate.ps1
   python main.py
   ```

3. Busca este mensaje al iniciar:
   ```
   ✅ Servicio de email configurado
   ```

Si ves ese mensaje, ¡la configuración es correcta!

---

## 🧪 Probar

1. Ve al frontend: http://localhost:3000
2. Haz clic en "¿Olvidaste tu contraseña?"
3. Ingresa un email registrado
4. Revisa tu correo electrónico

---

## 📍 Ubicación del Archivo

El archivo `.env` está en:
```
C:\xampp\htdocs\SoftwareWebBarberHome\backend\.env
```

---

## ⚠️ Notas Importantes

- **NO** subas el archivo `.env` a Git (ya está en .gitignore)
- **NO** compartas tus credenciales
- Para Gmail, usa siempre una "Contraseña de aplicación", nunca tu contraseña normal
- Si cambias las credenciales, siempre reinicia el backend

---

## 🆘 ¿Problemas?

Si tienes problemas editando el archivo:

1. Asegúrate de estar en la carpeta correcta: `backend`
2. Verifica que el archivo `.env` existe
3. Si no existe, créalo copiando de `.env.example` (si existe)
4. Usa un editor de texto simple (Notepad, VS Code, etc.)

