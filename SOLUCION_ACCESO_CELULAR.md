# Solución: Página Web No Disponible desde el Celular

## 🔍 Diagnóstico Rápido

Sigue estos pasos en orden para identificar el problema:

### Paso 1: Verificar que el Frontend esté Ejecutándose

1. **Abre una terminal PowerShell en la carpeta del proyecto**
2. **Ejecuta estos comandos uno por uno** (en PowerShell no puedes usar `&&`):

```powershell
cd frontend
npm run dev
```

3. **Deberías ver algo como:**
```
  VITE v5.x.x  ready in xxx ms

  ➜  Local:   http://localhost:3000/
  ➜  Network: http://192.168.x.x:3000/
```

4. **Si ves "Network: http://192.168.x.x:3000/"**, esa es la IP que debes usar en tu celular.

### Paso 2: Obtener tu IP Local Correcta

**Opción A: Usando el script (más fácil)**
```powershell
.\get-ip.ps1
```

**Opción B: Manualmente**
```powershell
ipconfig
```

Busca la sección de tu adaptador WiFi (no Ethernet) y anota la "Dirección IPv4".

### Paso 3: Verificar el Firewall de Windows

El firewall puede estar bloqueando el puerto 3000. Sigue estos pasos:

1. **Abre "Firewall de Windows Defender"**:
   - Presiona `Win + R`
   - Escribe: `wf.msc`
   - Presiona Enter

2. **Crea una regla de entrada**:
   - Haz clic en "Reglas de entrada" (Inbound Rules)
   - Haz clic en "Nueva regla..." (New Rule...)
   - Selecciona "Puerto" → Siguiente
   - Selecciona "TCP"
   - Selecciona "Puertos locales específicos"
   - Escribe: `3000`
   - Siguiente
   - Selecciona "Permitir la conexión"
   - Siguiente
   - Marca todas las casillas (Dominio, Privada, Pública)
   - Siguiente
   - Nombre: "Vite Dev Server - Puerto 3000"
   - Finalizar

3. **Repite el proceso para el puerto 8000** (backend):
   - Mismo proceso pero con puerto `8000`
   - Nombre: "FastAPI Backend - Puerto 8000"

### Paso 4: Verificar que Ambos Dispositivos Estén en la Misma Red

1. **En tu computadora:**
   - Abre PowerShell
   - Ejecuta: `ipconfig`
   - Anota los primeros 3 números de tu IP (ej: `192.168.1`)

2. **En tu celular:**
   - Ve a Configuración → WiFi
   - Conecta a la misma red WiFi que tu computadora
   - Verifica la IP del celular (debería empezar con los mismos 3 números)

### Paso 5: Probar la Conexión

1. **En tu computadora, abre el navegador y ve a:**
   ```
   http://localhost:3000
   ```
   Debe cargar correctamente.

2. **En tu celular, abre el navegador y ve a:**
   ```
   http://TU_IP:3000
   ```
   Ejemplo: `http://192.168.1.100:3000`

3. **Si aún no funciona, prueba desde otra computadora en la misma red:**
   - Si funciona desde otra computadora pero no desde el celular, puede ser un problema del navegador del celular
   - Si no funciona desde ninguna, el problema es el firewall o la configuración de red

## 🛠️ Soluciones Alternativas

### Solución 1: Usar ngrok (Acceso desde Cualquier Lugar)

Si quieres evitar problemas de red local, usa ngrok:

1. **Instala ngrok:**
   - Descarga desde: https://ngrok.com/download
   - O instala con: `npm install -g ngrok`

2. **Ejecuta ngrok:**
   ```powershell
   ngrok http 3000
   ```

3. **Usa la URL de ngrok** en tu celular:
   - Verás algo como: `https://abc123.ngrok.io`
   - Úsala en tu celular (funciona desde cualquier lugar)

### Solución 2: Verificar la Configuración de Vite

Asegúrate de que `vite.config.ts` tenga:

```typescript
server: {
  host: '0.0.0.0',  // ← Esto permite conexiones externas
  port: 3000,
  // ...
}
```

### Solución 3: Usar el Modo Host de Vite

Si el problema persiste, puedes forzar el modo host:

1. **Edita `package.json` en la carpeta frontend:**
   ```json
   "scripts": {
     "dev": "vite --host 0.0.0.0"
   }
   ```

2. **O ejecuta directamente:**
   ```powershell
   cd frontend
   npx vite --host 0.0.0.0
   ```

## 🔧 Comandos Útiles para Diagnóstico

### Verificar qué está escuchando en el puerto 3000:
```powershell
netstat -ano | findstr :3000
```

### Verificar conexiones de red:
```powershell
Get-NetTCPConnection -LocalPort 3000
```

### Probar conectividad desde el celular:
- Abre el navegador en el celular
- Intenta acceder a: `http://TU_IP:3000`
- Si ves un error específico, anótalo

## 📱 Errores Comunes y Soluciones

### Error: "ERR_CONNECTION_REFUSED"
- ✅ El frontend no está ejecutándose
- ✅ El firewall está bloqueando
- ✅ La IP es incorrecta

### Error: "ERR_NETWORK_CHANGED"
- ✅ El celular cambió de red
- ✅ Verifica que ambos estén en la misma WiFi

### Error: "ERR_TIMED_OUT"
- ✅ El firewall está bloqueando
- ✅ El frontend no está escuchando en 0.0.0.0

### La página carga pero no funciona (errores de API)
- ✅ El backend también debe ser accesible
- ✅ Verifica que el backend esté ejecutándose
- ✅ Verifica que el proxy en vite.config.ts esté configurado correctamente

## ✅ Checklist Final

Antes de intentar acceder desde el celular, verifica:

- [ ] Frontend ejecutándose (`npm run dev` en la carpeta frontend)
- [ ] Backend ejecutándose (`python main.py` en la carpeta backend)
- [ ] Firewall configurado (puertos 3000 y 8000 abiertos)
- [ ] IP local obtenida correctamente
- [ ] Celular y computadora en la misma red WiFi
- [ ] Vite configurado con `host: '0.0.0.0'`
- [ ] Probado desde `http://localhost:3000` en la computadora (debe funcionar)

## 🆘 Si Nada Funciona

1. **Usa ngrok** (la solución más fácil y confiable)
2. **Prueba desde otra computadora** en la misma red primero
3. **Verifica la configuración del router** (algunos routers bloquean comunicación entre dispositivos)
4. **Usa un hotspot móvil** y conecta ambos dispositivos a él

## 📞 Información para Debugging

Si necesitas ayuda adicional, proporciona:

1. **Salida de `npm run dev`** (especialmente la línea "Network:")
2. **Tu IP local** (de `ipconfig`)
3. **El error exacto** que ves en el celular
4. **El navegador** que estás usando en el celular
5. **Si funciona desde `localhost:3000`** en la computadora



