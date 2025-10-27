#!/bin/bash

# Script de despliegue para BarberHome
# Este script automatiza el proceso de despliegue en diferentes entornos

set -e  # Salir si cualquier comando falla

# Colores para output
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
BLUE='\033[0;34m'
NC='\033[0m' # No Color

# Función para imprimir mensajes con color
print_message() {
    echo -e "${GREEN}[INFO]${NC} $1"
}

print_warning() {
    echo -e "${YELLOW}[WARNING]${NC} $1"
}

print_error() {
    echo -e "${RED}[ERROR]${NC} $1"
}

print_header() {
    echo -e "${BLUE}================================${NC}"
    echo -e "${BLUE}  $1${NC}"
    echo -e "${BLUE}================================${NC}"
}

# Verificar prerrequisitos
check_prerequisites() {
    print_header "Verificando prerrequisitos"
    
    # Verificar Docker
    if ! command -v docker &> /dev/null; then
        print_error "Docker no está instalado"
        exit 1
    fi
    
    # Verificar Docker Compose
    if ! command -v docker-compose &> /dev/null; then
        print_error "Docker Compose no está instalado"
        exit 1
    fi
    
    # Verificar Node.js (para desarrollo)
    if [[ "$1" == "dev" ]] && ! command -v node &> /dev/null; then
        print_warning "Node.js no está instalado. Necesario para desarrollo frontend"
    fi
    
    # Verificar Python (para desarrollo)
    if [[ "$1" == "dev" ]] && ! command -v python3 &> /dev/null; then
        print_warning "Python 3 no está instalado. Necesario para desarrollo backend"
    fi
    
    print_message "Prerrequisitos verificados correctamente"
}

# Configurar variables de entorno
setup_environment() {
    local env=$1
    print_header "Configurando entorno: $env"
    
    # Copiar archivo de configuración
    if [[ ! -f "infra/.env" ]]; then
        cp infra/env.example infra/.env
        print_message "Archivo .env creado desde template"
        print_warning "Por favor, edita infra/.env con tus configuraciones"
    fi
    
    # Configurar variables específicas del entorno
    case $env in
        "dev")
            export ENVIRONMENT=development
            export DEBUG=true
            ;;
        "staging")
            export ENVIRONMENT=staging
            export DEBUG=false
            ;;
        "prod")
            export ENVIRONMENT=production
            export DEBUG=false
            ;;
    esac
    
    print_message "Entorno configurado: $env"
}

# Construir imágenes Docker
build_images() {
    print_header "Construyendo imágenes Docker"
    
    # Construir backend
    print_message "Construyendo imagen del backend..."
    docker build -t barberhome-backend ./backend
    
    # Construir frontend
    print_message "Construyendo imagen del frontend..."
    docker build -t barberhome-frontend ./frontend
    
    print_message "Imágenes construidas correctamente"
}

# Levantar servicios
start_services() {
    local env=$1
    print_header "Levantando servicios"
    
    cd infra
    
    # Detener servicios existentes
    print_message "Deteniendo servicios existentes..."
    docker-compose down
    
    # Levantar servicios
    print_message "Levantando servicios..."
    docker-compose up -d
    
    # Esperar a que los servicios estén listos
    print_message "Esperando a que los servicios estén listos..."
    sleep 30
    
    # Verificar salud de los servicios
    check_services_health
    
    cd ..
    print_message "Servicios levantados correctamente"
}

# Verificar salud de los servicios
check_services_health() {
    print_header "Verificando salud de los servicios"
    
    # Verificar PostgreSQL
    if docker-compose exec -T postgres pg_isready -U barberhome; then
        print_message "✅ PostgreSQL está funcionando"
    else
        print_error "❌ PostgreSQL no está funcionando"
        exit 1
    fi
    
    # Verificar Redis
    if docker-compose exec -T redis redis-cli ping | grep -q PONG; then
        print_message "✅ Redis está funcionando"
    else
        print_error "❌ Redis no está funcionando"
        exit 1
    fi
    
    # Verificar Backend
    if curl -f http://localhost:8000/health > /dev/null 2>&1; then
        print_message "✅ Backend está funcionando"
    else
        print_warning "⚠️  Backend puede no estar completamente listo"
    fi
    
    # Verificar Frontend
    if curl -f http://localhost:3000 > /dev/null 2>&1; then
        print_message "✅ Frontend está funcionando"
    else
        print_warning "⚠️  Frontend puede no estar completamente listo"
    fi
}

# Ejecutar migraciones
run_migrations() {
    print_header "Ejecutando migraciones de base de datos"
    
    cd backend
    
    # Instalar dependencias si no existen
    if [[ ! -d "venv" ]]; then
        print_message "Creando entorno virtual de Python..."
        python3 -m venv venv
    fi
    
    # Activar entorno virtual
    source venv/bin/activate
    
    # Instalar dependencias
    print_message "Instalando dependencias de Python..."
    pip install -r requirements.txt
    
    # Ejecutar migraciones
    print_message "Ejecutando migraciones de Alembic..."
    alembic upgrade head
    
    cd ..
    print_message "Migraciones ejecutadas correctamente"
}

# Cargar datos iniciales
load_initial_data() {
    print_header "Cargando datos iniciales"
    
    cd infra/scripts
    
    # Ejecutar script de seeds
    print_message "Ejecutando script de datos iniciales..."
    python3 seed_data.py
    
    cd ../..
    print_message "Datos iniciales cargados correctamente"
}

# Configurar SSL (solo para producción)
setup_ssl() {
    local env=$1
    
    if [[ "$env" == "prod" ]]; then
        print_header "Configurando SSL"
        
        # Crear directorio para certificados
        mkdir -p infra/nginx/ssl
        
        print_warning "Por favor, coloca tus certificados SSL en infra/nginx/ssl/"
        print_warning "Archivos necesarios: cert.pem y key.pem"
        
        # Actualizar configuración de Nginx
        if [[ -f "infra/nginx/ssl/cert.pem" ]] && [[ -f "infra/nginx/ssl/key.pem" ]]; then
            print_message "Certificados SSL encontrados"
            # Aquí se podría descomentar la configuración HTTPS en nginx.conf
        else
            print_warning "Certificados SSL no encontrados. Usando HTTP"
        fi
    fi
}

# Mostrar información de acceso
show_access_info() {
    print_header "Información de acceso"
    
    echo -e "${GREEN}🌐 URLs de acceso:${NC}"
    echo "   Frontend: http://localhost:3000"
    echo "   Backend API: http://localhost:8000"
    echo "   Documentación API: http://localhost:8000/docs"
    echo "   Health Check: http://localhost:8000/health"
    
    echo -e "\n${GREEN}🔑 Credenciales por defecto:${NC}"
    echo "   Admin: admin@barberhome.com / admin123"
    echo "   Cliente 1: cliente1@barberhome.com / cliente123"
    echo "   Cliente 2: cliente2@barberhome.com / cliente123"
    echo "   Barbero: barbero1@barberhome.com / barbero123"
    
    echo -e "\n${GREEN}📊 Base de datos:${NC}"
    echo "   Host: localhost:5432"
    echo "   Database: barberhome"
    echo "   User: barberhome"
    echo "   Password: barberhome123"
    
    echo -e "\n${GREEN}🔧 Comandos útiles:${NC}"
    echo "   Ver logs: docker-compose -f infra/docker-compose.yml logs -f"
    echo "   Detener: docker-compose -f infra/docker-compose.yml down"
    echo "   Reiniciar: docker-compose -f infra/docker-compose.yml restart"
}

# Función principal
main() {
    local env=${1:-dev}
    local skip_build=${2:-false}
    
    print_header "Desplegando BarberHome - Entorno: $env"
    
    # Verificar prerrequisitos
    check_prerequisites $env
    
    # Configurar entorno
    setup_environment $env
    
    # Construir imágenes si es necesario
    if [[ "$skip_build" != "true" ]]; then
        build_images
    fi
    
    # Levantar servicios
    start_services $env
    
    # Ejecutar migraciones
    run_migrations
    
    # Cargar datos iniciales
    load_initial_data
    
    # Configurar SSL si es producción
    setup_ssl $env
    
    # Mostrar información de acceso
    show_access_info
    
    print_header "¡Despliegue completado exitosamente! 🎉"
}

# Manejo de argumentos
case "${1:-}" in
    "dev"|"staging"|"prod")
        main "$@"
        ;;
    "help"|"-h"|"--help")
        echo "Uso: $0 [dev|staging|prod] [skip-build]"
        echo ""
        echo "Entornos disponibles:"
        echo "  dev      - Desarrollo (por defecto)"
        echo "  staging  - Staging"
        echo "  prod     - Producción"
        echo ""
        echo "Opciones:"
        echo "  skip-build - Saltar construcción de imágenes Docker"
        echo ""
        echo "Ejemplos:"
        echo "  $0 dev"
        echo "  $0 prod"
        echo "  $0 staging true"
        ;;
    *)
        print_error "Entorno no válido: ${1:-dev}"
        echo "Usa '$0 help' para ver la ayuda"
        exit 1
        ;;
esac


