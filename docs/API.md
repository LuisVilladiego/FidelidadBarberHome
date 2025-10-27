# BarberHome - Documentación de la API

## 📋 Información General

La API de BarberHome está construida con FastAPI y proporciona endpoints para el sistema de fidelización y marketplace.

- **Base URL**: `http://localhost:8000/api/v1`
- **Documentación interactiva**: `http://localhost:8000/docs`
- **Especificación OpenAPI**: `http://localhost:8000/openapi.json`

## 🔐 Autenticación

La API utiliza JWT (JSON Web Tokens) para la autenticación.

### Headers requeridos
```http
Authorization: Bearer <access_token>
Content-Type: application/json
```

### Flujo de autenticación
1. Registro de usuario
2. Solicitar código OTP
3. Verificar código OTP
4. Login con credenciales
5. Usar access_token en requests

## 📚 Endpoints

### Autenticación

#### POST `/auth/register`
Registrar nuevo usuario

**Request Body:**
```json
{
  "email": "usuario@ejemplo.com",
  "phone": "+573001234567",
  "first_name": "Juan",
  "last_name": "Pérez",
  "password": "contraseña123"
}
```

**Response:**
```json
{
  "id": "uuid",
  "email": "usuario@ejemplo.com",
  "phone": "+573001234567",
  "first_name": "Juan",
  "last_name": "Pérez",
  "role": "client",
  "is_active": true,
  "is_verified": false,
  "created_at": "2024-01-01T00:00:00Z"
}
```

#### POST `/auth/request-otp`
Solicitar código OTP

**Request Body:**
```json
{
  "phone": "+573001234567"
}
```

#### POST `/auth/verify-otp`
Verificar código OTP

**Request Body:**
```json
{
  "phone": "+573001234567",
  "code": "123456"
}
```

#### POST `/auth/login`
Iniciar sesión

**Request Body:**
```json
{
  "email": "usuario@ejemplo.com",
  "password": "contraseña123"
}
```

**Response:**
```json
{
  "access_token": "eyJ0eXAiOiJKV1QiLCJhbGciOiJIUzI1NiJ9...",
  "refresh_token": "eyJ0eXAiOiJKV1QiLCJhbGciOiJIUzI1NiJ9...",
  "token_type": "bearer"
}
```

#### GET `/auth/me`
Obtener información del usuario actual

**Headers:** `Authorization: Bearer <token>`

### Puntos y Billetera

#### GET `/points/wallet`
Obtener billetera del usuario

**Response:**
```json
{
  "id": "uuid",
  "user_id": "uuid",
  "balance": 150.00,
  "total_earned": 200.00,
  "total_redeemed": 50.00,
  "created_at": "2024-01-01T00:00:00Z"
}
```

#### GET `/points/transactions`
Obtener transacciones del usuario

**Query Parameters:**
- `skip`: Número de registros a omitir (default: 0)
- `limit`: Número máximo de registros (default: 100)

#### POST `/points/scan-qr`
Escanear código QR

**Request Body:**
```json
{
  "code": "BH_ABC123DEF456"
}
```

**Response:**
```json
{
  "id": "uuid",
  "wallet_id": "uuid",
  "user_id": "uuid",
  "type": "qr_scan",
  "amount": 50.00,
  "description": "Puntos por escanear QR: Corte premium",
  "created_at": "2024-01-01T00:00:00Z"
}
```

#### POST `/points/redeem`
Redimir puntos

**Request Body:**
```json
{
  "type": "redemption",
  "amount": 100.00,
  "description": "Redención por producto",
  "metadata": {"product_id": "uuid"}
}
```

### Productos

#### GET `/products`
Obtener lista de productos

**Query Parameters:**
- `skip`: Número de registros a omitir
- `limit`: Número máximo de registros
- `category`: Filtrar por categoría

**Response:**
```json
[
  {
    "id": "uuid",
    "title": "Corte de Cabello Premium",
    "description": "Corte profesional con lavado incluido",
    "price": 25000.00,
    "price_points": 100.00,
    "stock": 50,
    "category": "Servicios",
    "images": ["https://example.com/image.jpg"],
    "is_active": true,
    "created_at": "2024-01-01T00:00:00Z"
  }
]
```

#### GET `/products/{product_id}`
Obtener producto específico

### Pedidos

#### POST `/orders`
Crear nuevo pedido

**Request Body:**
```json
{
  "items": [
    {
      "product_id": "uuid",
      "quantity": 2
    }
  ],
  "shipping_address": "Dirección de envío",
  "notes": "Notas adicionales"
}
```

#### GET `/orders`
Obtener pedidos del usuario

#### GET `/orders/{order_id}`
Obtener pedido específico

#### PUT `/orders/{order_id}/cancel`
Cancelar pedido

### PQRS

#### POST `/pqrs`
Crear nueva PQRS

**Request Body:**
```json
{
  "type": "suggestion",
  "title": "Sugerencia de horarios",
  "message": "Sería genial tener horarios extendidos los fines de semana"
}
```

#### GET `/pqrs`
Obtener PQRS del usuario

#### GET `/pqrs/{pqrs_id}`
Obtener PQRS específica

### Administración

#### GET `/admin/stats`
Obtener estadísticas del sistema (solo admin)

**Response:**
```json
{
  "total_users": 150,
  "total_products": 25,
  "total_orders": 300,
  "total_qr_codes": 50,
  "total_points_earned": 15000.00,
  "total_points_redeemed": 5000.00,
  "active_pqrs": 5
}
```

#### POST `/points/qr-codes`
Crear código QR (solo admin)

**Request Body:**
```json
{
  "value": 50.00,
  "description": "Corte básico",
  "expires_at": "2024-12-31T23:59:59Z"
}
```

#### GET `/points/qr-codes`
Obtener códigos QR emitidos (solo admin)

#### POST `/products`
Crear producto (solo admin)

#### PUT `/products/{product_id}`
Actualizar producto (solo admin)

#### DELETE `/products/{product_id}`
Eliminar producto (solo admin)

## 📊 Códigos de Estado HTTP

- `200 OK` - Solicitud exitosa
- `201 Created` - Recurso creado exitosamente
- `400 Bad Request` - Solicitud malformada
- `401 Unauthorized` - No autenticado
- `403 Forbidden` - Sin permisos
- `404 Not Found` - Recurso no encontrado
- `422 Unprocessable Entity` - Error de validación
- `429 Too Many Requests` - Límite de velocidad excedido
- `500 Internal Server Error` - Error interno del servidor

## 🔄 Manejo de Errores

### Formato de error
```json
{
  "error": "ERROR_CODE",
  "message": "Descripción del error",
  "details": {
    "field": "Detalles adicionales"
  }
}
```

### Códigos de error comunes
- `VALIDATION_ERROR` - Error de validación de datos
- `AUTHENTICATION_ERROR` - Error de autenticación
- `AUTHORIZATION_ERROR` - Error de autorización
- `NOT_FOUND_ERROR` - Recurso no encontrado
- `CONFLICT_ERROR` - Conflicto con estado actual
- `RATE_LIMIT_ERROR` - Límite de velocidad excedido
- `QR_CODE_ERROR` - Error con código QR
- `POINTS_ERROR` - Error con sistema de puntos
- `SMS_ERROR` - Error enviando SMS

## 🔒 Rate Limiting

- **Endpoints generales**: 60 requests por minuto
- **Login**: 5 requests por minuto
- **Request OTP**: 3 requests por minuto
- **Scan QR**: 10 requests por minuto

## 📱 Ejemplos de Uso

### Flujo completo de escaneo QR

```javascript
// 1. Login
const loginResponse = await fetch('/api/v1/auth/login', {
  method: 'POST',
  headers: { 'Content-Type': 'application/json' },
  body: JSON.stringify({
    email: 'usuario@ejemplo.com',
    password: 'contraseña123'
  })
});
const { access_token } = await loginResponse.json();

// 2. Escanear QR
const scanResponse = await fetch('/api/v1/points/scan-qr', {
  method: 'POST',
  headers: {
    'Authorization': `Bearer ${access_token}`,
    'Content-Type': 'application/json'
  },
  body: JSON.stringify({
    code: 'BH_ABC123DEF456'
  })
});
const transaction = await scanResponse.json();

// 3. Verificar billetera
const walletResponse = await fetch('/api/v1/points/wallet', {
  headers: {
    'Authorization': `Bearer ${access_token}`
  }
});
const wallet = await walletResponse.json();
```

### Crear pedido con puntos

```javascript
const orderResponse = await fetch('/api/v1/orders', {
  method: 'POST',
  headers: {
    'Authorization': `Bearer ${access_token}`,
    'Content-Type': 'application/json'
  },
  body: JSON.stringify({
    items: [
      {
        product_id: 'uuid-del-producto',
        quantity: 1
      }
    ],
    shipping_address: 'Mi dirección'
  })
});
const order = await orderResponse.json();
```

## 🔧 Configuración de Desarrollo

### Variables de entorno
```env
DATABASE_URL=postgresql://barberhome:barberhome123@localhost:5432/barberhome
REDIS_URL=redis://localhost:6379/0
SECRET_KEY=your-secret-key
TWILIO_ACCOUNT_SID=your_twilio_sid
TWILIO_AUTH_TOKEN=your_twilio_token
TWILIO_PHONE_NUMBER=your_twilio_number
```

### Testing
```bash
# Ejecutar tests
cd backend
pytest tests/

# Tests con coverage
pytest --cov=app tests/
```

## 📞 Soporte

Para soporte técnico o consultas sobre la API:
- Email: soporte@barberhome.com
- Documentación interactiva: http://localhost:8000/docs
- Issues: [GitHub Issues](https://github.com/barberhome/issues)


