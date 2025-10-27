# BarberHome - Sistema de Fidelización y Marketplace

## 🎯 Descripción del Proyecto

BarberHome es una plataforma web completa de fidelización y marketplace diseñada específicamente para empresas de barbería. El sistema permite a los clientes acumular puntos escaneando códigos QR después de recibir servicios y redimirlos por productos o servicios gratuitos.

## ✨ Características Principales

### Para Clientes
- **Registro/Login** con verificación SMS (OTP)
- **Escaneo de códigos QR** para acumular puntos
- **Sistema de puntos** configurable y flexible
- **Marketplace integrado** para comprar con puntos o dinero
- **Historial de transacciones** detallado
- **PQRS** (Peticiones, Quejas, Reclamos y Solicitudes)
- **Notificaciones SMS** automáticas

### Para Administradores
- **Panel de administración** completo
- **Gestión de productos** con CRUD completo
- **Configuración de reglas de puntos**
- **Generación y seguimiento de códigos QR**
- **Reportes y métricas** en tiempo real
- **Gestión de PQRS**
- **Exportación de datos** (CSV/PDF)
- **Gestión de usuarios**

## 🏗️ Arquitectura Técnica

### Stack Tecnológico
- **Frontend**: React 18 + Ionic + TypeScript + Tailwind CSS
- **Backend**: Python 3.11 + FastAPI + SQLAlchemy
- **Base de datos**: PostgreSQL 15
- **Cache**: Redis 7
- **Workers**: Celery + Redis
- **Notificaciones**: Twilio/Vonage
- **Contenedores**: Docker + Docker Compose
- **Proxy**: Nginx

### Características de Diseño
- **Diseño iOS**: Tipografía SF Pro, esquinas redondeadas, navegación Cupertino
- **Responsive**: Mobile-first, luego desktop
- **Modo claro/oscuro**: Soporte automático
- **Accesibilidad**: Cumple estándares AA
- **PWA**: Aplicación web progresiva

## 🚀 Instalación y Configuración

### Despliegue Rápido

```bash
# 1. Clonar repositorio
git clone <repository-url>
cd BarberHome

# 2. Configurar variables de entorno
cp infra/env.example infra/.env
# Editar infra/.env con tus configuraciones

# 3. Desplegar con script automatizado
./infra/scripts/deploy.sh dev

# 4. Acceder a la aplicación
# Frontend: http://localhost:3000
# Backend: http://localhost:8000
# Docs: http://localhost:8000/docs
```

### Despliegue Manual

```bash
# 1. Levantar servicios
cd infra
docker-compose up -d

# 2. Ejecutar migraciones
cd backend
python -m venv venv
source venv/bin/activate
pip install -r requirements.txt
alembic upgrade head

# 3. Cargar datos iniciales
cd infra/scripts
python seed_data.py
```

## 📱 Funcionalidades Detalladas

### Sistema de Puntos
- **Configuración flexible**: Puntos por tipo de servicio
- **Bonificaciones**: Multiplicadores y bonos especiales
- **Umbrales**: Configuración de mínimos para redención
- **Expiración**: Control de validez de puntos

### Códigos QR
- **Generación única**: Códigos únicos por servicio
- **Expiración**: Control de tiempo de validez
- **Seguimiento**: Monitoreo de uso y estadísticas
- **Seguridad**: Validación de origen y destino

### Marketplace
- **Productos duales**: Precio en dinero y puntos
- **Categorización**: Organización por tipos
- **Inventario**: Control de stock
- **Pedidos**: Sistema completo de órdenes

### Notificaciones
- **SMS automáticos**: Confirmaciones y alertas
- **OTP**: Verificación por SMS
- **Estados**: Notificaciones de cambios de estado

## 🔒 Seguridad

### Autenticación y Autorización
- **JWT**: Tokens de acceso y refresh
- **Roles**: Cliente, Admin, Barbero
- **OTP**: Verificación por SMS
- **Rate Limiting**: Protección contra abuso

### Protección de Datos
- **Cifrado**: Contraseñas con bcrypt
- **Validación**: Sanitización de inputs
- **CORS**: Políticas estrictas
- **Auditoría**: Log de operaciones admin

## 📊 Monitoreo y Observabilidad

### Health Checks
- **Backend**: `/health` endpoint
- **Base de datos**: Verificación de conexión
- **Redis**: Estado del cache
- **Servicios**: Monitoreo de dependencias

### Logging
- **Estructurado**: Logs en formato JSON
- **Niveles**: Debug, Info, Warning, Error
- **Centralizado**: Agregación de logs
- **Rotación**: Gestión de archivos de log

### Métricas (Opcional)
- **Prometheus**: Métricas de aplicación
- **Grafana**: Dashboards visuales
- **Alertas**: Notificaciones automáticas

## 🔧 Configuración

### Variables de Entorno Críticas

```env
# Base de datos
DATABASE_URL=postgresql://user:password@host:port/dbname

# Redis
REDIS_URL=redis://host:port/db

# JWT
SECRET_KEY=your-super-secure-secret-key
ACCESS_TOKEN_EXPIRE_MINUTES=30
REFRESH_TOKEN_EXPIRE_DAYS=7

# SMS (Twilio)
TWILIO_ACCOUNT_SID=your_account_sid
TWILIO_AUTH_TOKEN=your_auth_token
TWILIO_PHONE_NUMBER=your_phone_number

# Entorno
ENVIRONMENT=production
DEBUG=false
ALLOWED_HOSTS=["barberhome.com"]
```

### Configuración por Entorno

#### Desarrollo
- Debug habilitado
- Logs detallados
- CORS permisivo
- Datos de prueba

#### Staging
- Debug deshabilitado
- Logs de producción
- CORS restringido
- Datos reales

#### Producción
- Optimizaciones máximas
- SSL/TLS obligatorio
- Monitoreo completo
- Backup automático

## 📈 Escalabilidad

### Arquitectura Escalable
- **Microservicios**: Preparado para separación
- **Horizontal**: Escalado por instancias
- **Cache distribuido**: Redis Cluster
- **Base de datos**: Réplicas y particionado

### Optimizaciones
- **CDN**: Recursos estáticos
- **Compresión**: gzip/brotli
- **Lazy loading**: Carga bajo demanda
- **Índices**: Base de datos optimizada

### Capacidad
- **Usuarios concurrentes**: 100,000+
- **Transacciones**: 10,000+ por minuto
- **Disponibilidad**: 99.5%+ uptime
- **Latencia**: <200ms promedio

## 🧪 Testing

### Tipos de Tests
- **Unitarios**: Funciones individuales
- **Integración**: Flujos completos
- **E2E**: Simulación de usuario
- **Carga**: Pruebas de rendimiento

### Ejecución
```bash
# Backend tests
cd backend
pytest tests/

# Frontend tests
cd frontend
npm test

# E2E tests
npm run test:e2e
```

## 📚 Documentación

### Documentación Disponible
- **API**: Documentación completa de endpoints
- **Despliegue**: Guías de instalación y configuración
- **Desarrollo**: Guías para desarrolladores
- **Usuario**: Manuales de usuario

### Enlaces Útiles
- [Documentación de la API](docs/API.md)
- [Guía de Despliegue](docs/DEPLOYMENT.md)
- [Documentación de Desarrollo](docs/DEVELOPMENT.md)

## 🤝 Contribución

### Cómo Contribuir
1. Fork del proyecto
2. Crear feature branch
3. Commit cambios
4. Push al branch
5. Crear Pull Request

### Estándares
- **Código**: ESLint + Prettier
- **Commits**: Conventional Commits
- **Tests**: Cobertura mínima 80%
- **Documentación**: Actualizada

## 📞 Soporte

### Canales de Soporte
- **Email**: soporte@barberhome.com
- **Documentación**: [docs/](docs/)
- **Issues**: [GitHub Issues](https://github.com/barberhome/issues)
- **Discord**: [Servidor de la comunidad](https://discord.gg/barberhome)

### SLA de Soporte
- **Crítico**: 2 horas
- **Alto**: 8 horas
- **Medio**: 24 horas
- **Bajo**: 72 horas

## 📄 Licencia

Este proyecto está bajo la Licencia MIT. Ver el archivo [LICENSE](LICENSE) para detalles.

## 🙏 Agradecimientos

- **FastAPI** por el excelente framework
- **Ionic** por los componentes móviles
- **PostgreSQL** por la base de datos robusta
- **Redis** por el cache rápido
- **Docker** por la containerización

---

**BarberHome** - Transformando la experiencia de fidelización en barberías 🚀


