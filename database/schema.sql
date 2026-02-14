-- =========================================
-- SCHEMA: Data Quality Monitoring
-- Database: data_quality_monitoring
-- Engine: MySQL
-- =========================================

-- -----------------------------
-- Tabla: clientes
-- -----------------------------
CREATE TABLE IF NOT EXISTS clientes (
    id_cliente INT PRIMARY KEY,
    nombre VARCHAR(100) NOT NULL,
    email VARCHAR(100),
    fecha_registro DATE NOT NULL
) ENGINE=InnoDB;

-- -----------------------------
-- Tabla: transacciones
-- -----------------------------
CREATE TABLE IF NOT EXISTS transacciones (
    id_transaccion INT PRIMARY KEY,
    fecha DATE NOT NULL,
    id_cliente INT NOT NULL,
    monto DECIMAL(12,2) NOT NULL,
    metodo_pago VARCHAR(50),
    estado VARCHAR(20),
    fecha_carga DATETIME DEFAULT CURRENT_TIMESTAMP,

    CONSTRAINT fk_transacciones_clientes
        FOREIGN KEY (id_cliente)
        REFERENCES clientes(id_cliente)
        ON DELETE RESTRICT
        ON UPDATE CASCADE
) ENGINE=InnoDB;

-- -----------------------------
-- Tabla: errores_data
-- -----------------------------
CREATE TABLE IF NOT EXISTS errores_data (
    id_error INT AUTO_INCREMENT PRIMARY KEY,
    id_transaccion INT,
    tipo_error VARCHAR(50) NOT NULL,
    descripcion VARCHAR(255),
    fecha_detectado DATETIME DEFAULT CURRENT_TIMESTAMP,

    CONSTRAINT fk_errores_transacciones
        FOREIGN KEY (id_transaccion)
        REFERENCES transacciones(id_transaccion)
        ON DELETE SET NULL
        ON UPDATE CASCADE
) ENGINE=InnoDB;

