from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
import uvicorn

# Crear aplicación FastAPI simple
app = FastAPI(
    title="BarberHome API",
    description="API para sistema de fidelización y marketplace de BarberHome",
    version="1.0.0"
)

# Configurar CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Health check endpoint simple
@app.get("/health")
async def health_check():
    """Endpoint de verificación de salud del sistema"""
    return {
        "status": "healthy",
        "message": "BarberHome API está funcionando",
        "version": "1.0.0"
    }

# Endpoint de prueba
@app.get("/")
async def root():
    """Endpoint raíz"""
    return {
        "message": "¡Bienvenido a BarberHome API!",
        "version": "1.0.0",
        "docs": "/docs"
    }

if __name__ == "__main__":
    print("🚀 Iniciando BarberHome API...")
    print("📖 Documentación disponible en: http://localhost:8000/docs")
    print("🔍 Health check en: http://localhost:8000/health")
    
    uvicorn.run(
        "simple_server:app",
        host="0.0.0.0",
        port=8000,
        reload=True,
        log_level="info"
    )
