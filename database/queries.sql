-- =========================================
-- QUERIES: Data Quality Monitoring
-- =========================================

-- =========================================
-- 1. CONSULTAS DE VALIDACIÓN DE DATOS
-- =========================================

-- Transacciones con montos negativos
SELECT 
    id_transaccion,
    fecha,
    id_cliente,
    monto,
    'MONTO_NEGATIVO' AS tipo_error
FROM transacciones
WHERE monto < 0;

-- Transacciones con fechas en el futuro
SELECT 
    id_transaccion,
    fecha,
    id_cliente,
    monto,
    'FECHA_FUTURA' AS tipo_error
FROM transacciones
WHERE fecha > CURDATE();

-- Transacciones con clientes que no existen
SELECT 
    t.id_transaccion,
    t.fecha,
    t.id_cliente,
    t.monto,
    'CLIENTE_INEXISTENTE' AS tipo_error
FROM transacciones t
LEFT JOIN clientes c ON t.id_cliente = c.id_cliente
WHERE c.id_cliente IS NULL;

-- Transacciones con valores NULL en campos críticos
SELECT 
    id_transaccion,
    fecha,
    id_cliente,
    monto,
    metodo_pago,
    'CAMPOS_NULOS' AS tipo_error
FROM transacciones
WHERE fecha IS NULL 
   OR id_cliente IS NULL 
   OR monto IS NULL
   OR metodo_pago IS NULL;

-- =========================================
-- 2. CONSULTAS DE REPORTE Y RESUMEN
-- =========================================

-- Resumen de errores detectados
SELECT 
    tipo_error,
    COUNT(*) AS cantidad_errores,
    DATE(fecha_detectado) AS fecha
FROM errores_data
GROUP BY tipo_error, DATE(fecha_detectado)
ORDER BY fecha DESC, cantidad_errores DESC;

-- Errores por transacción
SELECT 
    id_transaccion,
    COUNT(*) AS cantidad_errores,
    GROUP_CONCAT(tipo_error SEPARATOR ', ') AS tipos_error
FROM errores_data
WHERE id_transaccion IS NOT NULL
GROUP BY id_transaccion
ORDER BY cantidad_errores DESC;

-- Transacciones sin errores
SELECT 
    t.id_transaccion,
    t.fecha,
    t.id_cliente,
    c.nombre AS cliente,
    t.monto,
    t.metodo_pago,
    t.estado
FROM transacciones t
INNER JOIN clientes c ON t.id_cliente = c.id_cliente
WHERE t.id_transaccion NOT IN (
    SELECT DISTINCT id_transaccion 
    FROM errores_data 
    WHERE id_transaccion IS NOT NULL
)
ORDER BY t.fecha DESC;

-- =========================================
-- 3. CONSULTAS DE ANÁLISIS Y ESTADÍSTICAS
-- =========================================

-- Estadísticas por cliente
SELECT 
    c.id_cliente,
    c.nombre,
    COUNT(t.id_transaccion) AS total_transacciones,
    SUM(CASE WHEN e.id_error IS NOT NULL THEN 1 ELSE 0 END) AS transacciones_con_error,
    SUM(t.monto) AS monto_total,
    AVG(t.monto) AS monto_promedio
FROM clientes c
LEFT JOIN transacciones t ON c.id_cliente = t.id_cliente
LEFT JOIN errores_data e ON t.id_transaccion = e.id_transaccion
GROUP BY c.id_cliente, c.nombre
ORDER BY transacciones_con_error DESC;

-- Métodos de pago y calidad
SELECT 
    metodo_pago,
    COUNT(*) AS total_transacciones,
    COUNT(DISTINCT id_transaccion) AS transacciones_unicas,
    SUM(CASE WHEN id_transaccion IN (
        SELECT DISTINCT id_transaccion FROM errores_data
    ) THEN 1 ELSE 0 END) AS con_error,
    ROUND(100 * SUM(CASE WHEN id_transaccion IN (
        SELECT DISTINCT id_transaccion FROM errores_data
    ) THEN 1 ELSE 0 END) / COUNT(*), 2) AS porcentaje_error
FROM transacciones
GROUP BY metodo_pago
ORDER BY porcentaje_error DESC;

-- Calidad por rango de fechas
SELECT 
    DATE(fecha) AS fecha,
    COUNT(*) AS total_transacciones,
    SUM(monto) AS monto_total,
    COUNT(DISTINCT id_cliente) AS clientes_activos,
    (SELECT COUNT(DISTINCT id_transaccion) 
     FROM errores_data 
     WHERE DATE(fecha_detectado) = DATE(transacciones.fecha)) AS errores_detectados
FROM transacciones
GROUP BY DATE(fecha)
ORDER BY fecha DESC;

-- =========================================
-- 4. CONSULTAS DE MANTENIMIENTO
-- =========================================

-- Limpiar errores antiguos (más de 90 días)
DELETE FROM errores_data
WHERE fecha_detectado < DATE_SUB(NOW(), INTERVAL 90 DAY);

-- Ver estado de tablas
SELECT 
    TABLE_NAME,
    TABLE_ROWS,
    DATA_LENGTH,
    INDEX_LENGTH
FROM INFORMATION_SCHEMA.TABLES
WHERE TABLE_SCHEMA = 'data_quality_monitoring'
ORDER BY TABLE_ROWS DESC;

-- Índices existentes
SELECT 
    TABLE_NAME,
    INDEX_NAME,
    COLUMN_NAME,
    SEQ_IN_INDEX
FROM INFORMATION_SCHEMA.STATISTICS
WHERE TABLE_SCHEMA = 'data_quality_monitoring'
ORDER BY TABLE_NAME, INDEX_NAME;
