# Guía para Probar Códigos QR desde el Celular

Esta guía te ayudará a probar el sistema de códigos QR desde tu celular.

## 📋 Requisitos Previos

1. ✅ Backend ejecutándose en `http://localhost:8000`
2. ✅ Frontend ejecutándose en `http://localhost:3000`
3. ✅ Celular y computadora en la misma red WiFi
4. ✅ Usuario registrado en el sistema (puedes usar el panel de admin o registrarte como cliente)

## 🔍 Paso 1: Obtener tu IP Local

### En Windows:
1. Abre PowerShell o CMD
2. Ejecuta: `ipconfig`
3. Busca "Dirección IPv4" en la sección de tu adaptador WiFi
4. Anota la IP (ejemplo: `192.168.1.100`)

### En Mac/Linux:
1. Abre Terminal
2. Ejecuta: `ifconfig` o `ip addr`
3. Busca la IP de tu adaptador WiFi (generalmente `192.168.x.x`)

## 📱 Paso 2: Acceder a la App desde el Celular

1. **Asegúrate de que el frontend esté configurado para aceptar conexiones externas:**
   - El archivo `vite.config.ts` ya tiene `host: '0.0.0.0'`, así que está listo ✅

2. **En tu celular, abre el navegador y ve a:**
   ```
   http://TU_IP_LOCAL:3000
   ```
   Ejemplo: `http://192.168.1.100:3000`

3. **Si no carga, verifica:**
   - Que el firewall de Windows no esté bloqueando el puerto 3000
   - Que ambos dispositivos estén en la misma red WiFi
   - Que el frontend esté ejecutándose

## 🔐 Paso 3: Iniciar Sesión

1. Inicia sesión con tu cuenta (admin o cliente)
2. Si eres admin, puedes crear códigos QR desde el panel de administración
3. Si eres cliente, necesitarás que un admin cree códigos QR para ti

## 📸 Paso 4: Generar un Código QR (Como Admin)

1. Ve al panel de administración: `/admin`
2. Haz clic en "Códigos QR" o ve a `/admin/qr`
3. Haz clic en "Generar Nuevo QR"
4. Completa el formulario:
   - **Puntos**: Cantidad de puntos que otorgará (ej: 100)
   - **Descripción**: Descripción opcional (ej: "Promoción especial")
   - **Expira en (horas)**: Tiempo de validez (ej: 24)
   - **Límite de usos**: Deja vacío para ilimitado, o ingresa un número (ej: 5)
5. Haz clic en "Generar QR"
6. El código QR aparecerá en la lista

## 📲 Paso 5: Escanear el Código QR desde el Celular

### Opción A: Usando la App (Recomendado)

1. **En tu celular, dentro de la app:**
   - Ve al Dashboard o Billetera
   - Haz clic en "Escanear Código QR"
   - O ve directamente a `/qr-scanner`

2. **Permite el acceso a la cámara** cuando se solicite

3. **Apunta la cámara al código QR:**
   - Puedes mostrar el QR en otra pantalla (otra pestaña del navegador, otra computadora, o imprimirlo)
   - O usar otro dispositivo para mostrar el QR

4. **El escáner detectará automáticamente el código** y te pedirá confirmación

5. **Confirma el escaneo** y verás:
   - ✅ Mensaje de éxito con los puntos acreditados
   - 📱 SMS de notificación (si Twilio está configurado)
   - 💰 Saldo actualizado en tu billetera

### Opción B: Mostrar el QR en el Celular

1. **En la computadora (panel admin):**
   - Genera un código QR
   - Haz clic en el botón de descargar o copia la imagen

2. **Muestra el QR en otra pantalla:**
   - Abre la imagen en otra pestaña del navegador
   - O envíatela por WhatsApp/Email y ábrela en otro dispositivo
   - O imprímelo

3. **Escanéalo con la app** siguiendo los pasos de la Opción A

## 🧪 Casos de Prueba Recomendados

### 1. QR Simple (Un Solo Uso)
- Genera un QR con 50 puntos, sin límite de usos
- Escanéalo una vez → ✅ Debe funcionar
- Intenta escanearlo de nuevo → ❌ Debe decir "Ya has usado este código QR"

### 2. QR Reutilizable
- Genera un QR con 100 puntos, límite de 3 usos
- Escanéalo 3 veces (puedes usar diferentes usuarios) → ✅ Debe funcionar
- Intenta escanearlo una 4ta vez → ❌ Debe decir "ha alcanzado su límite de usos"

### 3. QR Expirado
- Genera un QR con 1 hora de expiración
- Espera 1 hora (o cambia la fecha en la base de datos)
- Intenta escanearlo → ❌ Debe decir "ha expirado"

### 4. QR Propio (Admin)
- Como admin, genera un QR
- Intenta escanearlo con tu propia cuenta → ❌ Debe decir "No puedes usar tu propio código QR"

### 5. Verificar Notificaciones SMS
- Escanea un QR exitosamente
- Verifica que recibas el SMS (o que aparezca en la consola del backend si Twilio no está configurado)

## 🐛 Solución de Problemas

### El celular no puede acceder a la app
- ✅ Verifica que ambos dispositivos estén en la misma red WiFi
- ✅ Verifica que el firewall no esté bloqueando el puerto 3000
- ✅ Prueba acceder desde otra computadora en la misma red primero

### La cámara no funciona
- ✅ Verifica los permisos del navegador para la cámara
- ✅ Asegúrate de usar HTTPS o localhost (algunos navegadores requieren HTTPS para la cámara)
- ✅ Prueba en otro navegador (Chrome, Firefox, Safari)

### El QR no se escanea
- ✅ Verifica que el código QR esté bien generado (debe verse claramente)
- ✅ Asegúrate de tener buena iluminación
- ✅ Mantén el QR a una distancia adecuada (ni muy cerca ni muy lejos)
- ✅ Verifica que el código QR contenga el formato correcto (debe empezar con "BH_")

### Error al escanear
- ✅ Verifica que estés autenticado en la app
- ✅ Verifica que el código QR esté activo en el panel de admin
- ✅ Revisa la consola del backend para ver el error específico

## 📝 Notas Importantes

1. **Formato del Código QR:**
   - Los códigos generados tienen el formato: `BH_XXXXXXXXXXXX`
   - Ejemplo: `BH_ABC123DEF4567890`

2. **Permisos de Cámara:**
   - El navegador pedirá permiso para acceder a la cámara
   - Debes permitirlo para que el escáner funcione

3. **Red Local:**
   - Ambos dispositivos (celular y computadora) deben estar en la misma red WiFi
   - No funcionará si el celular está usando datos móviles

4. **HTTPS:**
   - Algunos navegadores requieren HTTPS para acceder a la cámara
   - Si tienes problemas, considera configurar HTTPS local o usar un túnel (ngrok, localtunnel)

## 🚀 Alternativa: Usar ngrok para Acceso Externo

Si quieres probar desde cualquier lugar (no solo la red local):

1. **Instala ngrok:**
   ```bash
   npm install -g ngrok
   # o descárgalo desde https://ngrok.com/
   ```

2. **Ejecuta ngrok:**
   ```bash
   ngrok http 3000
   ```

3. **Usa la URL de ngrok** en tu celular (ej: `https://abc123.ngrok.io`)

¡Listo! Ahora puedes probar los códigos QR desde tu celular. 🎉



