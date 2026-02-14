import mysql.connector
from mysql.connector import Error
import pandas as pd
from datetime import datetime
from typing import Dict, List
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

OUTPUT_CSV = r"data/output/reporte_calidad.csv"


# =========================================
# Clase para gestionar reporte
# =========================================
class QualityReport:
    """Genera reportes de calidad de datos"""
    
    def __init__(self):
        self.timestamp = datetime.now()
        self.total_transactions = 0
        self.total_errors = 0
        self.errors_by_type = {}
        self.transactions_with_errors = []
        self.quality_score = 0.0
        self.generated_files = []
    
    def calculate_quality_score(self):
        """Calcula puntuación de calidad (0-100)"""
        if self.total_transactions == 0:
            self.quality_score = 0
        else:
            self.quality_score = max(0, 100 - (self.total_errors / self.total_transactions * 100))
    
    def get_grade(self) -> str:
        """Retorna calificación A, B, C, D, F"""
        if self.quality_score >= 95:
            return "A"
        elif self.quality_score >= 80:
            return "B"
        elif self.quality_score >= 65:
            return "C"
        elif self.quality_score >= 50:
            return "D"
        else:
            return "F"
    
    def to_dict(self) -> Dict:
        """Convierte reporte a diccionario"""
        return {
            "timestamp": self.timestamp.isoformat(),
            "total_transactions": self.total_transactions,
            "total_errors": self.total_errors,
            "quality_score": round(self.quality_score, 2),
            "grade": self.get_grade(),
            "errors_by_type": self.errors_by_type,
            "transactions_with_errors_count": len(self.transactions_with_errors),
            "generated_files": self.generated_files
        }


# =========================================
# Función de conexión
# =========================================
def get_db_connection():
    """Establece conexión a MySQL"""
    try:
        conn = mysql.connector.connect(**DB_CONFIG)
        return conn
    except Error as e:
        print(f"❌ Error conexión BD: {e}")
        raise


# =========================================
# Funciones de generación de reportes
# =========================================
def generate_quality_report(output_path: str = OUTPUT_CSV) -> Dict:
    """
    Genera reporte de calidad en CSV y JSON
    
    Args:
        output_path: Ruta al archivo CSV de salida
    
    Returns:
        Dict con información del reporte generado
    """
    report = QualityReport()
    
    try:
        print("\n" + "="*60)
        print("GENERANDO REPORTE DE CALIDAD")
        print("="*60)
        
        # ====== CONECTAR A BD ======
        print("\n🔗 Conectando a MySQL...")
        conn = get_db_connection()
        cursor = conn.cursor(dictionary=True)
        print("✔ Conexión establecida")
        
        # ====== OBTENER DATOS GENERALES ======
        print("\n📊 Recopilando datos...")
        
        # Total de transacciones
        cursor.execute("SELECT COUNT(*) as total FROM transacciones")
        report.total_transactions = cursor.fetchone()["total"]
        print(f"✔ Total transacciones: {report.total_transactions}")
        
        # Total de errores
        cursor.execute("SELECT COUNT(*) as total FROM errores_data")
        report.total_errors = cursor.fetchone()["total"]
        print(f"✔ Total errores: {report.total_errors}")
        
        # ====== OBTENER ERRORES POR TIPO ======
        print("\n📋 Errores por tipo...")
        cursor.execute("""
            SELECT tipo_error, COUNT(*) as cantidad
            FROM errores_data
            GROUP BY tipo_error
            ORDER BY cantidad DESC
        """)
        
        for row in cursor.fetchall():
            report.errors_by_type[row["tipo_error"]] = row["cantidad"]
        
        for error_type, count in report.errors_by_type.items():
            print(f"  • {error_type}: {count}")
        
        # ====== OBTENER TRANSACCIONES CON ERRORES ======
        print("\n🔍 Identificando transacciones con errores...")
        cursor.execute("""
            SELECT DISTINCT
                t.id_transaccion,
                t.fecha,
                c.nombre as cliente,
                t.monto,
                t.metodo_pago,
                GROUP_CONCAT(DISTINCT e.tipo_error SEPARATOR ', ') as errores,
                COUNT(DISTINCT e.id_error) as cantidad_errores
            FROM transacciones t
            LEFT JOIN clientes c ON t.id_cliente = c.id_cliente
            LEFT JOIN errores_data e ON t.id_transaccion = e.id_transaccion
            WHERE e.id_error IS NOT NULL
            GROUP BY t.id_transaccion, t.fecha, c.nombre, t.monto, t.metodo_pago
            ORDER BY cantidad_errores DESC, t.fecha DESC
        """)
        
        report.transactions_with_errors = cursor.fetchall()
        print(f"✔ {len(report.transactions_with_errors)} transacciones con errores")
        
        # ====== CALCULAR PUNTUACIÓN ======
        report.calculate_quality_score()
        
        # ====== GENERAR CSV ======
        print(f"\n💾 Generando CSV: {output_path}")
        
        # Crear directorio si no existe
        os.makedirs(os.path.dirname(output_path), exist_ok=True)
        
        # Preparar datos para CSV
        csv_data = []
        
        # Encabezado con resumen
        csv_data.append({
            "tipo": "RESUMEN",
            "fecha_reporte": report.timestamp.isoformat(),
            "total_transacciones": report.total_transactions,
            "total_errores": report.total_errors,
            "calidad": f"{report.quality_score:.2f}%",
            "calificacion": report.get_grade(),
            "detalles": ""
        })
        
        # Espaciador
        csv_data.append({
            "tipo": "",
            "fecha_reporte": "",
            "total_transacciones": "",
            "total_errores": "",
            "calidad": "",
            "calificacion": "",
            "detalles": ""
        })
        
        # Errores por tipo
        csv_data.append({
            "tipo": "ERRORES_POR_TIPO",
            "fecha_reporte": "",
            "total_transacciones": "",
            "total_errores": "",
            "calidad": "",
            "calificacion": "",
            "detalles": ""
        })
        
        for error_type, count in report.errors_by_type.items():
            csv_data.append({
                "tipo": error_type,
                "fecha_reporte": "",
                "total_transacciones": "",
                "total_errores": count,
                "calidad": "",
                "calificacion": "",
                "detalles": ""
            })
        
        # Espaciador
        csv_data.append({
            "tipo": "",
            "fecha_reporte": "",
            "total_transacciones": "",
            "total_errores": "",
            "calidad": "",
            "calificacion": "",
            "detalles": ""
        })
        
        # Transacciones con errores
        csv_data.append({
            "tipo": "TRANSACCIONES_CON_ERRORES",
            "fecha_reporte": "",
            "total_transacciones": "",
            "total_errores": "",
            "calidad": "",
            "calificacion": "",
            "detalles": ""
        })
        
        for trans in report.transactions_with_errors:
            csv_data.append({
                "tipo": "TRANSACCION",
                "fecha_reporte": trans["fecha"],
                "total_transacciones": trans["id_transaccion"],
                "total_errores": trans["cantidad_errores"],
                "calidad": trans["cliente"] or "N/A",
                "calificacion": f"${trans['monto']}",
                "detalles": trans["errores"]
            })
        
        # Convertir a DataFrame y guardar
        df = pd.DataFrame(csv_data)
        df.to_csv(output_path, index=False, encoding='utf-8-sig')
        print(f"✔ Reporte CSV generado: {output_path}")
        report.generated_files.append(output_path)
        
        # ====== GENERAR JSON ======
        json_path = output_path.replace(".csv", "_details.json")
        
        json_data = {
            "reporte": report.to_dict(),
            "detalles_transacciones": [
                {
                    "id_transaccion": t["id_transaccion"],
                    "fecha": str(t["fecha"]),
                    "cliente": t["cliente"],
                    "monto": float(t["monto"]),
                    "metodo_pago": t["metodo_pago"],
                    "errores": t["errores"],
                    "cantidad_errores": t["cantidad_errores"]
                }
                for t in report.transactions_with_errors
            ]
        }
        
        with open(json_path, "w", encoding="utf-8") as f:
            json.dump(json_data, f, indent=2, ensure_ascii=False)
        
        print(f"✔ Reporte JSON generado: {json_path}")
        report.generated_files.append(json_path)
        
        # ====== GENERAR STATISTICAS ======
        print("\n📈 Generando estadísticas...")
        
        # Estadísticas por cliente
        cursor.execute("""
            SELECT 
                c.nombre,
                COUNT(t.id_transaccion) AS total_transacciones,
                COUNT(DISTINCT CASE WHEN e.id_error IS NOT NULL THEN e.id_transaccion END) AS transacciones_con_error,
                ROUND(100 * COUNT(DISTINCT CASE WHEN e.id_error IS NOT NULL THEN e.id_transaccion END) / 
                    COUNT(t.id_transaccion), 2) AS porcentaje_error,
                ROUND(SUM(t.monto), 2) AS monto_total
            FROM clientes c
            LEFT JOIN transacciones t ON c.id_cliente = t.id_cliente
            LEFT JOIN errores_data e ON t.id_transaccion = e.id_transaccion
            GROUP BY c.nombre
            ORDER BY porcentaje_error DESC
            LIMIT 10
        """)
        
        stats_path = output_path.replace(".csv", "_stats.csv")
        stats_df = pd.DataFrame(cursor.fetchall())
        
        if not stats_df.empty:
            stats_df.to_csv(stats_path, index=False, encoding='utf-8-sig')
            print(f"✔ Estadísticas por cliente: {stats_path}")
            report.generated_files.append(stats_path)
        
        # ====== RESUMEN FINAL ======
        print("\n" + "="*60)
        print("REPORTE FINAL")
        print("="*60)
        print(f"Calificación: {report.get_grade()} ({report.quality_score:.2f}%)")
        print(f"Total transacciones: {report.total_transactions}")
        print(f"Total errores: {report.total_errors}")
        print(f"Transacciones con error: {len(report.transactions_with_errors)}")
        print(f"\nErrores por tipo:")
        for error_type, count in report.errors_by_type.items():
            print(f"  • {error_type}: {count}")
        print(f"\nArchivos generados:")
        for file in report.generated_files:
            print(f"  ✔ {file}")
        print("="*60 + "\n")
        
        cursor.close()
        conn.close()
        
        return report.to_dict()
        
    except Exception as e:
        print(f"❌ Error crítico: {e}")
        return {
            "status": "ERROR",
            "message": str(e)
        }


# =========================================
# Punto de entrada
# =========================================
if __name__ == "__main__":
    result = generate_quality_report()
    print("📊 Resultado del reporte (JSON):")
    print(json.dumps(result, indent=2, ensure_ascii=False))
