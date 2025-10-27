# BarberHome - Sistema de Fidelización y Marketplace

## 🎯 Descripción

BarberHome es una plataforma web de fidelización y marketplace diseñada para empresas de barbería. Los clientes pueden acumular puntos escaneando códigos QR después de recibir servicios y redimirlos por productos o servicios gratuitos.

## 🏗️ Arquitectura

### Stack Tecnológico
- **Frontend**: React + Ionic (diseño iOS)
- **Backend**: Python + FastAPI
- **Base de datos**: PostgreSQL
- **Cache**: Redis
- **Workers**: Celery
- **Notificaciones**: Twilio/Vonage
- **Contenedores**: Docker + docker-compose

### Estructura del Proyecto
```
BarberHome/
├── backend/                 # API FastAPI
│   ├── app/
│   │   ├── api/            # Endpoints
│   │   ├── core/           # Configuración
│   │   ├── models/         # Modelos SQLAlchemy
│   │   ├── schemas/        # Pydantic schemas
│   │   ├── services/       # Lógica de negocio
│   │   └── utils/          # Utilidades
│   ├── alembic/            # Migraciones DB
│   ├── tests/              # Tests backend
│   └── requirements.txt
├── frontend/               # App React + Ionic
│   ├── src/
│   │   ├── components/     # Componentes UI
│   │   ├── pages/          # Páginas
│   │   ├── services/       # API calls
│   │   ├── hooks/          # Custom hooks
│   │   └── utils/          # Utilidades
│   ├── public/
│   └── package.json
├── infra/                  # Infraestructura
│   ├── docker-compose.yml
│   ├── nginx/
│   ├── scripts/
│   └── seeds/
└── docs/                   # Documentación
```

## 🚀 Instalación y Configuración

### Prerrequisitos
- Docker y Docker Compose
- Node.js 18+
- Python 3.11+

### Desarrollo Local

1. **Clonar el repositorio**
```bash
git clone <repository-url>
cd BarberHome
```

2. **Configurar variables de entorno**
```bash
cp infra/.env.example infra/.env
# Editar infra/.env con tus configuraciones
```

3. **Levantar servicios con Docker**
```bash
cd infra
docker-compose up -d
```

4. **Instalar dependencias del frontend**
```bash
cd frontend
npm install
npm start
```

5. **Ejecutar migraciones**
```bash
cd backend
alembic upgrade head
```

6. **Cargar datos iniciales**
```bash
python scripts/seed_data.py
```

### Acceso a la aplicación
- Frontend: http://localhost:3000
- Backend API: http://localhost:8000
- Documentación API: http://localhost:8000/docs

## 📱 Funcionalidades

### Cliente
- Registro/Login con verificación SMS
- Escaneo de códigos QR para acumular puntos
- Redención de puntos por productos/servicios
- Marketplace integrado
- Historial de transacciones
- PQRS (Peticiones, Quejas, Reclamos y Solicitudes)

### Administrador
- Gestión de productos
- Configuración de reglas de puntos
- Generación de códigos QR
- Reportes y métricas
- Gestión de PQRS
- Exportación de datos

## 🔧 Configuración de Producción

### Variables de Entorno Críticas
```env
# Base de datos
DATABASE_URL=postgresql://user:password@host:port/dbname

# Redis
REDIS_URL=redis://host:port

# SMS (Twilio)
TWILIO_ACCOUNT_SID=your_account_sid
TWILIO_AUTH_TOKEN=your_auth_token
TWILIO_PHONE_NUMBER=your_phone_number

# JWT
SECRET_KEY=your_secret_key
ALGORITHM=HS256
ACCESS_TOKEN_EXPIRE_MINUTES=30
REFRESH_TOKEN_EXPIRE_DAYS=7
```

### Despliegue
1. Configurar servidor con Docker
2. Configurar Nginx como reverse proxy
3. Configurar SSL/TLS
4. Configurar backup de base de datos
5. Configurar monitoreo básico

## 🧪 Testing

### Backend
```bash
cd backend
pytest tests/
```

### Frontend
```bash
cd frontend
npm test
```

### E2E
```bash
npm run test:e2e
```

## 📊 Monitoreo

### Health Checks
- Backend: `GET /health`
- Base de datos: `GET /health/db`
- Redis: `GET /health/redis`

### Métricas (Opcional)
- Prometheus: http://localhost:9090
- Grafana: http://localhost:3001

## 🔒 Seguridad

- Autenticación JWT con refresh tokens
- Rate limiting en endpoints críticos
- Validación y sanitización de inputs
- Protección contra XSS, CSRF, SQLi
- CORS configurado
- Contraseñas cifradas con bcrypt

## 📈 Escalabilidad

- Arquitectura preparada para microservicios
- Cache con Redis
- Workers asíncronos con Celery
- Base de datos optimizada con índices
- CDN para recursos estáticos
- Balanceador de carga (Nginx)

## 🤝 Contribución

1. Fork el proyecto
2. Crear feature branch (`git checkout -b feature/AmazingFeature`)
3. Commit cambios (`git commit -m 'Add some AmazingFeature'`)
4. Push al branch (`git push origin feature/AmazingFeature`)
5. Abrir Pull Request

## 📄 Licencia

Este proyecto está bajo la Licencia MIT - ver el archivo [LICENSE](LICENSE) para detalles.

## 📞 Soporte

Para soporte técnico o consultas:
- Email: soporte@barberhome.com
- Documentación: [docs/](docs/)
- Issues: [GitHub Issues](https://github.com/barberhome/issues)



