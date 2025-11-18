# 📋 Instrucciones para Ejecutar BarberHome

## 🚨 IMPORTANTE: Antes de Ejecutar

### 1. **Iniciar Docker Desktop**
   - Abre Docker Desktop en Windows
   - Espera a que Docker esté completamente iniciado
   - Verifica que el icono de Docker en la bandeja del sistema muestre "Docker Desktop is running"

### 2. **Levantar Servicios de Base de Datos**
   Abre PowerShell en el directorio del proyecto y ejecuta:
   ```powershell
   docker-compose -f docker-compose-simple.yml up -d
   ```
   
   Esto iniciará:
   - PostgreSQL en el puerto 5432
   - Redis en el puerto 6379

### 3. **Ejecutar Backend (Terminal 1)**
   ```powershell
   cd backend
   .\venv\Scripts\Activate.ps1
   python main.py
   ```
   
   Deberías ver:
   - ✅ Redis conectado correctamente (o advertencia si no está disponible)
   - ✅ PostgreSQL conectado correctamente
   - INFO: Uvicorn running on http://0.0.0.0:8000

### 4. **Ejecutar Frontend (Terminal 2)**
   ```powershell
   cd frontend
   npm run dev
   ```
   
   El frontend estará disponible en:
   - http://localhost:3000
   - o http://localhost:5173

## ✅ Verificación

1. **Backend**: Abre http://localhost:8000/docs
2. **Frontend**: Abre http://localhost:3000
3. **Health Check**: Abre http://localhost:8000/health

## 🔧 Si hay Problemas

### Error: "Docker no está ejecutándose"
- Inicia Docker Desktop manualmente
- Espera 30 segundos para que Docker inicie completamente
- Vuelve a ejecutar `docker-compose -f docker-compose-simple.yml up -d`

### Error: "PostgreSQL connection refused"
- Verifica que Docker esté ejecutándose: `docker ps`
- Deberías ver los contenedores `barberhome_postgres` y `barberhome_redis`
- Si no están, ejecuta: `docker-compose -f docker-compose-simple.yml up -d`

### Error: "Redis no disponible"
- Redis es opcional para funcionalidades básicas
- El sistema funcionará sin Redis, pero sin cache
- Si necesitas Redis, asegúrate de que Docker esté ejecutándose

## 📱 URLs del Sistema

- **Frontend**: http://localhost:3000
- **Backend API**: http://localhost:8000
- **Documentación API**: http://localhost:8000/docs
- **Health Check**: http://localhost:8000/health





