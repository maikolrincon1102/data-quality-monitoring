# Configuración de Base de Datos
# ===============================

import os
from dotenv import load_dotenv

# Cargar variables de entorno desde .env
load_dotenv()

# Credenciales de conexión MySQL
DB_CONFIG = {
    "host": os.getenv("DB_HOST", "localhost"),
    "user": os.getenv("DB_USER", "root"),
    "password": os.getenv("DB_PASSWORD", ""),
    "database": os.getenv("DB_NAME", "data_quality_monitoring")
}

# Rutas de archivos
INPUT_CSV = r"data/input/transacciones.csv"
OUTPUT_DIR = r"data/output"
LOG_DIR = r"logs"

# Configuración de reportes
REPORT_CONFIG = {
    "include_details": True,
    "include_stats": True,
    "max_errors_per_report": 1000
}

# Métodos de pago válidos
VALID_PAYMENT_METHODS = [
    "tarjeta_credito",
    "tarjeta_debito",
    "transferencia",
    "efectivo"
]

# Estados válidos de transacción
VALID_STATUS = [
    "completada",
    "pendiente",
    "cancelada"
]

# Campos requeridos
REQUIRED_FIELDS = [
    "id_transaccion",
    "fecha",
    "id_cliente",
    "monto",
    "metodo_pago",
    "estado"
]
