# BarberHome - Guía de Despliegue

## 🚀 Despliegue Rápido

### Prerrequisitos
- Docker y Docker Compose
- Node.js 18+ (para desarrollo)
- Python 3.11+ (para desarrollo)

### Despliegue con Docker (Recomendado)

1. **Clonar el repositorio**
```bash
git clone <repository-url>
cd BarberHome
```

2. **Configurar variables de entorno**
```bash
cp infra/env.example infra/.env
# Editar infra/.env con tus configuraciones
```

3. **Desplegar con script automatizado**
```bash
# Desarrollo
./infra/scripts/deploy.sh dev

# Staging
./infra/scripts/deploy.sh staging

# Producción
./infra/scripts/deploy.sh prod
```

4. **Acceder a la aplicación**
- Frontend: http://localhost:3000
- Backend API: http://localhost:8000
- Documentación API: http://localhost:8000/docs

### Despliegue Manual

1. **Levantar servicios**
```bash
cd infra
docker-compose up -d
```

2. **Ejecutar migraciones**
```bash
cd backend
python -m venv venv
source venv/bin/activate  # En Windows: venv\Scripts\activate
pip install -r requirements.txt
alembic upgrade head
```

3. **Cargar datos iniciales**
```bash
cd infra/scripts
python seed_data.py
```

## 🔧 Configuración

### Variables de Entorno Críticas

```env
# Base de datos
DATABASE_URL=postgresql://barberhome:barberhome123@localhost:5432/barberhome

# Redis
REDIS_URL=redis://localhost:6379/0

# JWT
SECRET_KEY=your-secret-key-change-in-production
ACCESS_TOKEN_EXPIRE_MINUTES=30
REFRESH_TOKEN_EXPIRE_DAYS=7

# Twilio (SMS)
TWILIO_ACCOUNT_SID=your_account_sid
TWILIO_AUTH_TOKEN=your_auth_token
TWILIO_PHONE_NUMBER=your_phone_number
```

### Configuración de Producción

1. **SSL/TLS**
```bash
# Colocar certificados en infra/nginx/ssl/
cp your-cert.pem infra/nginx/ssl/cert.pem
cp your-key.pem infra/nginx/ssl/key.pem
```

2. **Variables de entorno de producción**
```env
ENVIRONMENT=production
DEBUG=false
ALLOWED_HOSTS=["barberhome.com", "www.barberhome.com"]
SECRET_KEY=your-super-secure-secret-key
```

3. **Base de datos de producción**
```env
DATABASE_URL=postgresql://user:password@prod-host:5432/barberhome_prod
```

## 📊 Monitoreo

### Health Checks
- Backend: `GET /health`
- Base de datos: Verificar logs de PostgreSQL
- Redis: Verificar logs de Redis

### Logs
```bash
# Ver todos los logs
docker-compose -f infra/docker-compose.yml logs -f

# Ver logs específicos
docker-compose -f infra/docker-compose.yml logs -f backend
docker-compose -f infra/docker-compose.yml logs -f frontend
```

### Métricas (Opcional)
Para habilitar métricas con Prometheus y Grafana:

1. **Agregar servicios a docker-compose.yml**
```yaml
prometheus:
  image: prom/prometheus
  ports:
    - "9090:9090"
  volumes:
    - ./infra/prometheus/prometheus.yml:/etc/prometheus/prometheus.yml

grafana:
  image: grafana/grafana
  ports:
    - "3001:3000"
  environment:
    - GF_SECURITY_ADMIN_PASSWORD=admin
```

2. **Acceder a métricas**
- Prometheus: http://localhost:9090
- Grafana: http://localhost:3001 (admin/admin)

## 🔒 Seguridad

### Configuración de Seguridad

1. **Cambiar contraseñas por defecto**
```bash
# Cambiar contraseña de PostgreSQL
docker-compose exec postgres psql -U barberhome -c "ALTER USER barberhome PASSWORD 'new-secure-password';"
```

2. **Configurar firewall**
```bash
# Permitir solo puertos necesarios
ufw allow 80/tcp
ufw allow 443/tcp
ufw allow 22/tcp
ufw enable
```

3. **Configurar SSL**
- Usar Let's Encrypt para certificados gratuitos
- Configurar redirección HTTP a HTTPS
- Usar HSTS headers

### Backup de Base de Datos

```bash
# Backup manual
docker-compose exec postgres pg_dump -U barberhome barberhome > backup_$(date +%Y%m%d_%H%M%S).sql

# Restaurar backup
docker-compose exec -T postgres psql -U barberhome barberhome < backup_file.sql
```

## 🚨 Solución de Problemas

### Problemas Comunes

1. **Error de conexión a base de datos**
```bash
# Verificar que PostgreSQL esté funcionando
docker-compose exec postgres pg_isready -U barberhome

# Verificar logs
docker-compose logs postgres
```

2. **Error de permisos de Docker**
```bash
# Agregar usuario al grupo docker
sudo usermod -aG docker $USER
# Reiniciar sesión
```

3. **Puerto ya en uso**
```bash
# Verificar qué proceso usa el puerto
sudo netstat -tulpn | grep :8000
# Detener proceso o cambiar puerto en docker-compose.yml
```

4. **Error de memoria insuficiente**
```bash
# Aumentar memoria para Docker
# En Docker Desktop: Settings > Resources > Memory
```

### Comandos de Diagnóstico

```bash
# Estado de contenedores
docker-compose ps

# Uso de recursos
docker stats

# Espacio en disco
docker system df

# Limpiar recursos no utilizados
docker system prune -a
```

## 📈 Escalabilidad

### Escalado Horizontal

1. **Balanceador de carga**
```yaml
# Agregar múltiples instancias
backend:
  deploy:
    replicas: 3
```

2. **Base de datos**
- Configurar réplicas de lectura
- Implementar particionado por usuario
- Usar connection pooling

3. **Cache distribuido**
- Redis Cluster para alta disponibilidad
- Cache de sesiones compartido

### Optimizaciones de Rendimiento

1. **CDN para recursos estáticos**
2. **Compresión gzip/brotli**
3. **Lazy loading en frontend**
4. **Índices de base de datos optimizados**

## 📞 Soporte

Para soporte técnico:
- Email: soporte@barberhome.com
- Documentación: [docs/](docs/)
- Issues: [GitHub Issues](https://github.com/barberhome/issues)

## 📄 Licencia

Este proyecto está bajo la Licencia MIT - ver el archivo [LICENSE](LICENSE) para detalles.


