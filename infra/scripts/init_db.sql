-- Script de inicialización de la base de datos
-- Este script se ejecuta automáticamente al crear el contenedor de PostgreSQL

-- Crear base de datos si no existe
SELECT 'CREATE DATABASE barberhome'
WHERE NOT EXISTS (SELECT FROM pg_database WHERE datname = 'barberhome')\gexec

-- Conectar a la base de datos barberhome
\c barberhome;

-- Crear extensiones necesarias
CREATE EXTENSION IF NOT EXISTS "uuid-ossp";
CREATE EXTENSION IF NOT EXISTS "pg_trgm";

-- Crear índices adicionales para optimización
-- (Los índices principales se crean con Alembic)

-- Índice para búsquedas de texto completo en productos
CREATE INDEX IF NOT EXISTS idx_products_search 
ON products USING gin(to_tsvector('spanish', title || ' ' || COALESCE(description, '')));

-- Índice para transacciones por fecha
CREATE INDEX IF NOT EXISTS idx_transactions_date 
ON transactions (created_at DESC);

-- Índice para códigos QR por estado
CREATE INDEX IF NOT EXISTS idx_qr_codes_status 
ON qr_codes (status, created_at DESC);

-- Índice para pedidos por estado
CREATE INDEX IF NOT EXISTS idx_orders_status 
ON orders (status, created_at DESC);

-- Índice para PQRS por estado
CREATE INDEX IF NOT EXISTS idx_pqrs_status 
ON pqrs (status, created_at DESC);

-- Función para limpiar códigos OTP expirados
CREATE OR REPLACE FUNCTION cleanup_expired_otp_codes()
RETURNS void AS $$
BEGIN
    DELETE FROM otp_codes 
    WHERE expires_at < NOW() AND is_used = false;
END;
$$ LANGUAGE plpgsql;

-- Función para actualizar estadísticas de billetera
CREATE OR REPLACE FUNCTION update_wallet_stats()
RETURNS trigger AS $$
BEGIN
    IF TG_OP = 'INSERT' THEN
        -- Actualizar estadísticas cuando se crea una transacción
        UPDATE wallets 
        SET 
            total_earned = (
                SELECT COALESCE(SUM(amount), 0) 
                FROM transactions 
                WHERE wallet_id = NEW.wallet_id 
                AND amount > 0
            ),
            total_redeemed = (
                SELECT COALESCE(SUM(ABS(amount)), 0) 
                FROM transactions 
                WHERE wallet_id = NEW.wallet_id 
                AND amount < 0
            )
        WHERE id = NEW.wallet_id;
        
        RETURN NEW;
    END IF;
    
    RETURN NULL;
END;
$$ LANGUAGE plpgsql;

-- Trigger para actualizar estadísticas automáticamente
DROP TRIGGER IF EXISTS trigger_update_wallet_stats ON transactions;
CREATE TRIGGER trigger_update_wallet_stats
    AFTER INSERT ON transactions
    FOR EACH ROW
    EXECUTE FUNCTION update_wallet_stats();

-- Vista para estadísticas de usuarios
CREATE OR REPLACE VIEW user_stats AS
SELECT 
    u.id,
    u.email,
    u.first_name,
    u.last_name,
    u.role,
    u.is_active,
    u.created_at,
    w.balance,
    w.total_earned,
    w.total_redeemed,
    COUNT(t.id) as total_transactions,
    COUNT(o.id) as total_orders,
    COUNT(p.id) as total_pqrs
FROM users u
LEFT JOIN wallets w ON u.id = w.user_id
LEFT JOIN transactions t ON u.id = t.user_id
LEFT JOIN orders o ON u.id = o.user_id
LEFT JOIN pqrs p ON u.id = p.user_id
GROUP BY u.id, w.id;

-- Vista para estadísticas de productos
CREATE OR REPLACE VIEW product_stats AS
SELECT 
    p.id,
    p.title,
    p.category,
    p.price,
    p.price_points,
    p.stock,
    p.is_active,
    COUNT(oi.id) as times_ordered,
    SUM(oi.quantity) as total_quantity_sold,
    SUM(oi.total_price) as total_revenue,
    SUM(oi.total_points) as total_points_used
FROM products p
LEFT JOIN order_items oi ON p.id = oi.product_id
LEFT JOIN orders o ON oi.order_id = o.id
WHERE o.status != 'cancelled' OR o.status IS NULL
GROUP BY p.id;

-- Configurar parámetros de PostgreSQL para optimización
ALTER SYSTEM SET shared_preload_libraries = 'pg_stat_statements';
ALTER SYSTEM SET track_activity_query_size = 2048;
ALTER SYSTEM SET pg_stat_statements.track = 'all';
ALTER SYSTEM SET log_min_duration_statement = 1000;
ALTER SYSTEM SET log_line_prefix = '%t [%p]: [%l-1] user=%u,db=%d,app=%a,client=%h ';

-- Crear usuario para monitoreo (opcional)
-- CREATE USER barberhome_monitor WITH PASSWORD 'monitor123';
-- GRANT CONNECT ON DATABASE barberhome TO barberhome_monitor;
-- GRANT USAGE ON SCHEMA public TO barberhome_monitor;
-- GRANT SELECT ON ALL TABLES IN SCHEMA public TO barberhome_monitor;

-- Mensaje de confirmación
SELECT 'Base de datos BarberHome inicializada correctamente' as message;


