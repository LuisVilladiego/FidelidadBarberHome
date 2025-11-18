# 🔄 Cómo Reiniciar el Backend

## 🚀 Método Rápido

### Paso 1: Detener el servidor actual

Si el servidor está corriendo en una terminal:
- Presiona `Ctrl + C` para detenerlo

### Paso 2: Iniciar el servidor

Abre PowerShell en la carpeta `backend` y ejecuta:

```powershell
cd C:\xampp\htdocs\SoftwareWebBarberHome\backend
.\venv\Scripts\Activate.ps1
python main.py
```

---

## ✅ Verificar que está funcionando

Después de iniciar, deberías ver:

```
✅ PostgreSQL conectado correctamente
✅ Redis conectado correctamente (o advertencia si no está disponible)
INFO: Uvicorn running on http://0.0.0.0:8000
```

Y si SMTP está configurado:
```
✅ Servicio de email configurado
```

---

## 🔍 Verificar en el navegador

Abre en tu navegador:
- **Health Check**: http://localhost:8000/health
- **Documentación API**: http://localhost:8000/docs

---

## ⚠️ Si hay errores

### Error: "PostgreSQL no está disponible"
1. Abre Docker Desktop
2. Ejecuta: `docker-compose -f docker-compose-simple.yml up -d`
3. Espera unos segundos
4. Reinicia el backend

### Error: "Module not found"
1. Asegúrate de que el entorno virtual esté activado
2. Instala las dependencias: `pip install -r requirements.txt`

### Error: "Port already in use"
1. El puerto 8000 está ocupado
2. Detén el proceso que está usando el puerto
3. O cambia el puerto en `main.py`

---

## 📝 Comandos Útiles

### Ver procesos de Python corriendo:
```powershell
Get-Process python
```

### Detener todos los procesos de Python:
```powershell
Stop-Process -Name python -Force
```

### Verificar si el puerto 8000 está en uso:
```powershell
netstat -ano | findstr :8000
```

---

## 🎯 Resumen

1. **Detener**: `Ctrl + C` en la terminal donde corre el servidor
2. **Iniciar**: 
   ```powershell
   cd backend
   .\venv\Scripts\Activate.ps1
   python main.py
   ```
3. **Verificar**: http://localhost:8000/health

