# Migración: Verificación de Email

Este documento explica cómo aplicar los cambios necesarios para la verificación por email.

## Cambios Realizados

1. **Modelo User**: Se agregó el campo `email_verified` (Boolean)
2. **Modelo OTPCode**: Se agregaron campos `email`, `otp_type` y se hizo `phone` nullable

## Opción 1: Usar Alembic (Recomendado)

Si tu proyecto ya tiene migraciones con Alembic:

```bash
cd backend
.\venv\Scripts\Activate.ps1
alembic upgrade head
```

## Opción 2: Ejecutar SQL Directamente

Si prefieres ejecutar el SQL directamente en PostgreSQL:

```bash
# Conectarse a PostgreSQL
psql -U barberhome -d barberhome

# O usando Docker
docker exec -i barberhome_postgres psql -U barberhome -d barberhome < backend/scripts/add_email_verification.sql
```

O ejecuta el contenido de `backend/scripts/add_email_verification.sql` directamente en tu cliente de PostgreSQL.

## Opción 3: Ejecutar desde Python

Si tienes acceso a la base de datos desde Python:

```python
from app.core.database import engine
from sqlalchemy import text

with engine.connect() as conn:
    with open('backend/scripts/add_email_verification.sql', 'r') as f:
        sql = f.read()
        conn.execute(text(sql))
        conn.commit()
```

## Verificación

Después de aplicar los cambios, verifica que todo funcione:

1. El backend debería iniciar sin errores
2. Al registrarse, debería aparecer un mensaje de código OTP en la terminal del backend
3. En el perfil, deberías ver "Email Verificado: No" con un botón para verificar

## Notas

- Los usuarios existentes tendrán `email_verified = False` por defecto
- Los códigos OTP existentes seguirán funcionando con `otp_type = 'phone'`
- Los nuevos códigos de email usarán `otp_type = 'email'`





