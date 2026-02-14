import mysql.connector
from datetime import date
import os
from dotenv import load_dotenv

load_dotenv()

# -----------------------------
# Configuración DB
# -----------------------------
DB_CONFIG = {
    "host": os.getenv("DB_HOST", "localhost"),
    "user": os.getenv("DB_USER", "root"),
    "password": os.getenv("DB_PASSWORD", ""),
    "database": os.getenv("DB_NAME", "data_quality_monitoring")
}

# -----------------------------
# Reglas de calidad
# -----------------------------
def check_negative_amount(row):
    return row["monto"] < 0

def check_future_date(row):
    return row["fecha"] > date.today()

def check_missing_client(row, valid_clients):
    return row["id_cliente"] not in valid_clients


# -----------------------------
# Proceso principal
# -----------------------------
def run_quality_checks():
    conn = mysql.connector.connect(**DB_CONFIG)
    cursor = conn.cursor(dictionary=True)

    # Clientes válidos
    cursor.execute("SELECT id_cliente FROM clientes")
    valid_clients = {r["id_cliente"] for r in cursor.fetchall()}

    # Transacciones
    cursor.execute("""
        SELECT id_transaccion, fecha, id_cliente, monto
        FROM transacciones
    """)
    transactions = cursor.fetchall()

    errors = []

    for row in transactions:
        if check_negative_amount(row):
            errors.append(
                (row["id_transaccion"], "MONTO_NEGATIVO", "Monto negativo")
            )

        if check_future_date(row):
            errors.append(
                (row["id_transaccion"], "FECHA_FUTURA", "Fecha en el futuro")
            )

        if check_missing_client(row, valid_clients):
            errors.append(
                (row["id_transaccion"], "CLIENTE_INEXISTENTE", "Cliente no existe")
            )

    if errors:
        cursor.executemany("""
            INSERT INTO errores_data (id_transaccion, tipo_error, descripcion)
            VALUES (%s, %s, %s)
        """, errors)
        conn.commit()

    print(f"✔ Validación ejecutada. Errores detectados: {len(errors)}")

    cursor.close()
    conn.close()


if __name__ == "__main__":
    run_quality_checks()
