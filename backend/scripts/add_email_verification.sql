-- Script SQL para agregar soporte de verificación por email
-- Este script puede ejecutarse directamente en PostgreSQL si prefieres no usar Alembic

-- Agregar campo email_verified a la tabla users
ALTER TABLE users 
ADD COLUMN IF NOT EXISTS email_verified BOOLEAN NOT NULL DEFAULT FALSE;

-- Actualizar la tabla otp_codes para soportar email
-- Hacer phone nullable
ALTER TABLE otp_codes 
ALTER COLUMN phone DROP NOT NULL;

-- Agregar columna email
ALTER TABLE otp_codes 
ADD COLUMN IF NOT EXISTS email VARCHAR(255);

-- Agregar columna otp_type
ALTER TABLE otp_codes 
ADD COLUMN IF NOT EXISTS otp_type VARCHAR(20) NOT NULL DEFAULT 'phone';

-- Crear índice para email
CREATE INDEX IF NOT EXISTS ix_otp_codes_email ON otp_codes(email);

-- Actualizar registros existentes para tener un tipo por defecto
UPDATE otp_codes 
SET otp_type = 'phone' 
WHERE otp_type IS NULL OR otp_type = '';





