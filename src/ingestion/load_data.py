import mysql.connector
from mysql.connector import Error
import pandas as pd
from datetime import datetime
from typing import Dict, List, Tuple
import os
import json

# =========================================
# Configuración
# =========================================
import os
from dotenv import load_dotenv

load_dotenv()

DB_CONFIG = {
    "host": os.getenv("DB_HOST", "localhost"),
    "user": os.getenv("DB_USER", "root"),
    "password": os.getenv("DB_PASSWORD", ""),
    "database": os.getenv("DB_NAME", "data_quality_monitoring")
}

INPUT_CSV = r"data/input/transacciones.csv"


# =========================================
# Clase para gestionar métricas de carga
# =========================================
class LoadMetrics:
    """Almacena métricas de carga de datos"""
    
    def __init__(self):
        self.total_rows_read = 0
        self.rows_inserted = 0
        self.rows_skipped = 0
        self.rows_duplicated = 0
        self.errors = []
        self.timestamp = datetime.now()
        self.status = "PENDING"
    
    def add_error(self, row_num: int, error_msg: str, row_data: Dict = None):
        """Agrega un error al reporte"""
        self.errors.append({
            "row": row_num,
            "error": error_msg,
            "data": row_data
        })
        self.rows_skipped += 1
    
    def get_status(self) -> str:
        """Retorna estado de la carga"""
        if self.rows_inserted == 0 and len(self.errors) > 0:
            return "FAILED"
        elif len(self.errors) > 0:
            return "PARTIAL"
        elif self.rows_inserted > 0:
            return "SUCCESS"
        return "NO_DATA"
    
    def to_dict(self) -> Dict:
        """Convierte métricas a diccionario"""
        return {
            "timestamp": self.timestamp.isoformat(),
            "status": self.get_status(),
            "total_rows_read": self.total_rows_read,
            "rows_inserted": self.rows_inserted,
            "rows_skipped": self.rows_skipped,
            "rows_duplicated": self.rows_duplicated,
            "success_rate_percent": round(
                (self.rows_inserted / self.total_rows_read * 100) if self.total_rows_read > 0 else 0, 
                2
            ),
            "errors_count": len(self.errors),
            "errors": self.errors[:10]  # Primeros 10 errores
        }


# =========================================
# Funciones de validación de datos
# =========================================
def validate_row(row: Dict, row_num: int) -> Tuple[bool, str]:
    """
    Valida una fila del CSV antes de insertar
    
    Returns:
        Tuple (is_valid, error_message)
    """
    # Verificar campos requeridos
    required_fields = ["id_transaccion", "fecha", "id_cliente", "monto", "metodo_pago", "estado"]
    for field in required_fields:
        if pd.isna(row.get(field)) or row.get(field) == "":
            return False, f"Campo requerido vacío: {field}"
    
    # Validar ID transacción
    try:
        int(row["id_transaccion"])
    except (ValueError, TypeError):
        return False, f"id_transaccion no es número válido: {row['id_transaccion']}"
    
    # Validar ID cliente
    try:
        int(row["id_cliente"])
    except (ValueError, TypeError):
        return False, f"id_cliente no es número válido: {row['id_cliente']}"
    
    # Validar monto
    try:
        monto = float(row["monto"])
        if monto < 0:
            return False, f"Monto negativo: {monto}"
    except (ValueError, TypeError):
        return False, f"Monto no es número válido: {row['monto']}"
    
    # Validar formato de fecha (YYYY-MM-DD)
    try:
        datetime.strptime(str(row["fecha"]), "%Y-%m-%d")
    except (ValueError, TypeError):
        return False, f"Fecha inválida (usar YYYY-MM-DD): {row['fecha']}"
    
    # Validar método de pago
    metodos_validos = ["tarjeta_credito", "tarjeta_debito", "transferencia", "efectivo"]
    if str(row["metodo_pago"]).lower() not in metodos_validos:
        return False, f"Método de pago inválido: {row['metodo_pago']}"
    
    # Validar estado
    estados_validos = ["completada", "pendiente", "cancelada"]
    if str(row["estado"]).lower() not in estados_validos:
        return False, f"Estado inválido: {row['estado']}"
    
    return True, ""


def get_db_connection():
    """Establece conexión a MySQL"""
    try:
        conn = mysql.connector.connect(**DB_CONFIG)
        return conn
    except Error as e:
        print(f"❌ Error conexión BD: {e}")
        raise


# =========================================
# Función principal de carga
# =========================================
def load_data_from_csv(csv_path: str = INPUT_CSV) -> Dict:
    """
    Carga datos desde CSV a MySQL
    
    Args:
        csv_path: Ruta al archivo CSV
    
    Returns:
        Dict con métricas de carga
    """
    metrics = LoadMetrics()
    
    try:
        # ====== VERIFICAR ARCHIVO ======
        print("\n" + "="*50)
        print("INICIANDO CARGA DE DATOS")
        print("="*50)
        
        if not os.path.exists(csv_path):
            print(f"❌ Archivo no encontrado: {csv_path}")
            return {
                "status": "ERROR",
                "message": f"Archivo no encontrado: {csv_path}"
            }
        
        print(f"\n📂 Leyendo archivo: {csv_path}")
        
        # ====== LEER CSV ======
        try:
            df = pd.read_csv(csv_path)
        except Exception as e:
            print(f"❌ Error leyendo CSV: {e}")
            return {
                "status": "ERROR",
                "message": f"Error leyendo CSV: {str(e)}"
            }
        
        metrics.total_rows_read = len(df)
        print(f"✔ {metrics.total_rows_read} filas leídas del CSV")
        
        if metrics.total_rows_read == 0:
            print("⚠️  CSV vacío")
            return metrics.to_dict()
        
        # ====== CONECTAR A BD ======
        print("\n🔗 Conectando a MySQL...")
        conn = get_db_connection()
        cursor = conn.cursor()
        print("✔ Conexión establecida")
        
        # ====== OBTENER IDs EXISTENTES (para detectar duplicados) ======
        print("\n🔍 Verificando transacciones existentes...")
        cursor.execute("SELECT id_transaccion FROM transacciones")
        existing_ids = {row[0] for row in cursor.fetchall()}
        print(f"✔ {len(existing_ids)} transacciones existentes")
        
        # ====== PROCESAR Y VALIDAR FILAS ======
        print(f"\n✅ Validando {metrics.total_rows_read} filas...")
        valid_rows = []
        
        for idx, (row_num, row) in enumerate(df.iterrows(), 1):
            row_dict = row.to_dict()
            
            # Verificar duplicado
            if int(row_dict["id_transaccion"]) in existing_ids:
                metrics.rows_duplicated += 1
                continue
            
            # Validar fila
            is_valid, error_msg = validate_row(row_dict, row_num)
            if not is_valid:
                metrics.add_error(row_num, error_msg, row_dict)
                continue
            
            valid_rows.append(row_dict)
            
            # Mostrar progreso
            if idx % 100 == 0:
                print(f"  ... Procesadas {idx}/{metrics.total_rows_read} filas")
        
        print(f"✔ Validación completada")
        print(f"  • Filas válidas: {len(valid_rows)}")
        print(f"  • Duplicadas: {metrics.rows_duplicated}")
        print(f"  • Con errores: {metrics.rows_skipped}")
        
        # ====== INSERTAR DATOS ======
        if valid_rows:
            print(f"\n💾 Insertando {len(valid_rows)} filas en transacciones...")
            
            insert_query = """
                INSERT INTO transacciones 
                (id_transaccion, fecha, id_cliente, monto, metodo_pago, estado)
                VALUES (%s, %s, %s, %s, %s, %s)
            """
            
            data_to_insert = [
                (
                    int(row["id_transaccion"]),
                    row["fecha"],
                    int(row["id_cliente"]),
                    float(row["monto"]),
                    row["metodo_pago"].lower(),
                    row["estado"].lower()
                )
                for row in valid_rows
            ]
            
            try:
                cursor.executemany(insert_query, data_to_insert)
                conn.commit()
                metrics.rows_inserted = len(valid_rows)
                print(f"✔ {metrics.rows_inserted} filas insertadas exitosamente")
            except Error as e:
                conn.rollback()
                print(f"❌ Error en inserción: {e}")
                metrics.add_error(0, f"Error batch insert: {str(e)}")
        else:
            print("⚠️  No hay filas válidas para insertar")
        
        # ====== RESUMEN FINAL ======
        print("\n" + "="*50)
        print("RESUMEN DE CARGA")
        print("="*50)
        print(f"Total leído: {metrics.total_rows_read}")
        print(f"Insertadas: {metrics.rows_inserted}")
        print(f"Duplicadas: {metrics.rows_duplicated}")
        print(f"Con errores: {metrics.rows_skipped}")
        print(f"Tasa de éxito: {metrics.to_dict()['success_rate_percent']}%")
        print(f"Estado: {metrics.get_status()}")
        print("="*50 + "\n")
        
        cursor.close()
        conn.close()
        
        return metrics.to_dict()
        
    except Exception as e:
        print(f"❌ Error crítico: {e}")
        return {
            "status": "ERROR",
            "message": str(e),
            "metrics": metrics.to_dict()
        }


# =========================================
# Punto de entrada
# =========================================
if __name__ == "__main__":
    result = load_data_from_csv()
    print("📈 Resultado de carga (JSON):")
    print(json.dumps(result, indent=2, ensure_ascii=False))
