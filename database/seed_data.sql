-- ================================
-- DATOS DE PRUEBA - CLIENTES
-- ================================

INSERT INTO clientes (id_cliente, nombre, email, fecha_registro) VALUES
(1, 'Juan Pérez', 'juan.perez@email.com', '2023-01-10'),
(2, 'María Gómez', 'maria.gomez@email.com', '2023-02-15'),
(3, 'Carlos Ruiz', 'carlos.ruiz@email.com', '2023-03-20');

-- ================================
-- DATOS DE PRUEBA - TRANSACCIONES
-- ================================

INSERT INTO transacciones (id_transaccion, fecha, id_cliente, monto, metodo_pago, estado) VALUES
-- Transacción válida
(1001, '2024-01-05', 1, 150000.00, 'TARJETA', 'OK'),

-- Monto negativo (ERROR)
(1002, '2024-01-06', 2, -50000.00, 'EFECTIVO', 'OK'),

-- Fecha futura (ERROR)
(1003, '2030-05-01', 1, 20000.00, 'TRANSFERENCIA', 'OK'),

-- Cliente inexistente (ERROR lógico, pasa SQL pero falla calidad)
(1004, '2024-01-07', 999, 75000.00, 'TARJETA', 'OK'),

-- Duplicado de ID (ERROR)
(1001, '2024-01-08', 3, 90000.00, 'TARJETA', 'OK');
