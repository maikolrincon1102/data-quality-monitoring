#!/usr/bin/env python3
# -*- coding: utf-8 -*-

"""
SISTEMA DE MONITOREO DE CALIDAD DE DATOS
Pipeline principal de orquestación

Flujo:
1. Cargar datos desde CSV
2. Ejecutar validaciones de calidad
3. Generar reportes
"""

import sys
import os
from datetime import datetime
from typing import Dict
import json
import time

# Agregar ruta de src
sys.path.insert(0, os.path.join(os.path.dirname(__file__), 'src'))

from ingestion.load_data import load_data_from_csv
from quality.quality_checks import run_quality_checks
from reporting.generate_report import generate_quality_report


# =========================================
# Configuración
# =========================================

LOG_DIR = "logs"
RESULTS_DIR = "data/output"


# =========================================
# Utilidades de logging
# =========================================

def ensure_directories():
    """Crea directorios necesarios si no existen"""
    for directory in [LOG_DIR, RESULTS_DIR]:
        os.makedirs(directory, exist_ok=True)


def log_message(message: str, level: str = "INFO"):
    """Registra mensaje con timestamp"""
    timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    log_entry = f"[{timestamp}] [{level}] {message}"
    print(log_entry)
    
    # Guardar en archivo de log
    log_file = os.path.join(LOG_DIR, "pipeline.log")
    with open(log_file, "a", encoding="utf-8") as f:
        f.write(log_entry + "\n")


def print_header(title: str):
    """Imprime encabezado formateado"""
    width = 70
    print("\n" + "="*width)
    print(title.center(width))
    print("="*width)


def print_section(section: str):
    """Imprime sección"""
    print(f"\n{'─'*70}")
    print(f"▶ {section}")
    print(f"{'─'*70}")


# =========================================
# Clase Pipeline
# =========================================

class DataQualityPipeline:
    """Orquesta el pipeline completo de calidad de datos"""
    
    def __init__(self):
        self.start_time = None
        self.end_time = None
        self.results = {
            "metadata": {
                "timestamp": datetime.now().isoformat(),
                "version": "1.0.0",
                "status": "PENDING"
            },
            "stages": {}
        }
    
    def run(self) -> Dict:
        """Ejecuta el pipeline completo"""
        self.start_time = time.time()
        
        try:
            print_header("DATA QUALITY MONITORING PIPELINE v1.0")
            log_message("Iniciando pipeline de calidad de datos", "INFO")
            
            # Crear directorios
            ensure_directories()
            
            # ====== STAGE 1: Cargar datos ======
            print_section("STAGE 1: Carga de datos desde CSV")
            load_result = self._run_load_stage()
            
            # ====== STAGE 2: Validaciones ======
            print_section("STAGE 2: Validaciones de calidad")
            quality_result = self._run_quality_stage()
            
            # ====== STAGE 3: Reportes ======
            print_section("STAGE 3: Generación de reportes")
            report_result = self._run_report_stage()
            
            # ====== RESUMEN FINAL ======
            self._print_final_summary(load_result, quality_result, report_result)
            
            # Actualizar estado general
            self.results["metadata"]["status"] = "SUCCESS"
            log_message("Pipeline completado exitosamente", "INFO")
            
        except Exception as e:
            self.results["metadata"]["status"] = "FAILED"
            log_message(f"Error crítico en pipeline: {str(e)}", "ERROR")
            print(f"\n❌ Error crítico: {e}\n")
        
        finally:
            self.end_time = time.time()
            duration = self.end_time - self.start_time
            self.results["metadata"]["duration_seconds"] = round(duration, 2)
        
        return self.results
    
    def _run_load_stage(self) -> Dict:
        """Ejecuta stage de carga de datos"""
        try:
            log_message("Iniciando carga de datos", "INFO")
            print("🚀 Ejecutando load_data.py...")
            
            result = load_data_from_csv()
            self.results["stages"]["load"] = result
            
            if result.get("status") in ["SUCCESS", "PARTIAL"]:
                log_message(
                    f"Carga completada: {result.get('rows_inserted', 0)} filas insertadas",
                    "INFO"
                )
                return result
            else:
                log_message(f"Error en carga: {result.get('message')}", "ERROR")
                raise Exception(f"Load stage failed: {result.get('message')}")
        
        except Exception as e:
            log_message(f"Error en load stage: {str(e)}", "ERROR")
            raise
    
    def _run_quality_stage(self) -> Dict:
        """Ejecuta stage de validaciones"""
        try:
            log_message("Iniciando validaciones de calidad", "INFO")
            print("🔍 Ejecutando quality_checks.py...")
            
            result = run_quality_checks()
            self.results["stages"]["quality"] = result
            
            if result.get("status") != "ERROR":
                status = result.get("status", "UNKNOWN")
                error_count = result.get("total_errors", 0)
                log_message(
                    f"Validaciones completadas: {error_count} errores encontrados ({status})",
                    "INFO"
                )
                return result
            else:
                log_message(f"Error en validaciones: {result.get('message')}", "ERROR")
                raise Exception(f"Quality stage failed: {result.get('message')}")
        
        except Exception as e:
            log_message(f"Error en quality stage: {str(e)}", "ERROR")
            raise
    
    def _run_report_stage(self) -> Dict:
        """Ejecuta stage de generación de reportes"""
        try:
            log_message("Iniciando generación de reportes", "INFO")
            print("📊 Ejecutando generate_report.py...")
            
            result = generate_quality_report()
            self.results["stages"]["report"] = result
            
            if result.get("status") != "ERROR":
                grade = result.get("grade", "N/A")
                quality_score = result.get("quality_score", 0)
                files = result.get("generated_files", [])
                log_message(
                    f"Reportes generados: Grado {grade} ({quality_score}%) - {len(files)} archivos",
                    "INFO"
                )
                return result
            else:
                log_message(f"Error en reportes: {result.get('message')}", "ERROR")
                raise Exception(f"Report stage failed: {result.get('message')}")
        
        except Exception as e:
            log_message(f"Error en report stage: {str(e)}", "ERROR")
            raise
    
    def _print_final_summary(self, load_result, quality_result, report_result):
        """Imprime resumen final del pipeline"""
        print_header("RESUMEN FINAL DEL PIPELINE")
        
        print("\n📈 ESTADÍSTICAS:")
        print(f"  • Transacciones cargadas: {load_result.get('rows_inserted', 0)}")
        print(f"  • Tasa de carga: {load_result.get('success_rate_percent', 0):.2f}%")
        
        print(f"\n✓ VALIDACIONES:")
        print(f"  • Total transacciones validadas: {quality_result.get('total_transactions', 0)}")
        print(f"  • Total errores encontrados: {quality_result.get('total_errors', 0)}")
        print(f"  • Tasa de error: {quality_result.get('error_rate_percent', 0):.2f}%")
        print(f"  • Estado: {quality_result.get('status', 'UNKNOWN')}")
        
        print(f"\n📊 CALIDAD DE DATOS:")
        print(f"  • Puntuación: {report_result.get('quality_score', 0):.2f}/100")
        print(f"  • Calificación: {report_result.get('grade', 'N/A')}")
        print(f"  • Transacciones con error: {report_result.get('transactions_with_errors_count', 0)}")
        
        if quality_result.get('errors_by_type'):
            print(f"\n🔴 ERRORES POR TIPO:")
            for error_type, count in quality_result.get('errors_by_type', {}).items():
                print(f"  • {error_type}: {count}")
        
        if report_result.get('generated_files'):
            print(f"\n📁 ARCHIVOS GENERADOS:")
            for file in report_result.get('generated_files', []):
                print(f"  ✔ {file}")
        
        print("\n")
    
    def save_results(self, output_file: str = None) -> str:
        """Guarda resultados del pipeline en JSON"""
        if output_file is None:
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            output_file = os.path.join(RESULTS_DIR, f"pipeline_results_{timestamp}.json")
        
        os.makedirs(os.path.dirname(output_file), exist_ok=True)
        
        with open(output_file, "w", encoding="utf-8") as f:
            json.dump(self.results, f, indent=2, ensure_ascii=False)
        
        print(f"✔ Resultados guardados en: {output_file}")
        log_message(f"Resultados guardados en {output_file}", "INFO")
        
        return output_file


# =========================================
# Utilidades CLI
# =========================================

def print_banner():
    """Imprime banner inicial"""
    banner = """
    ╔════════════════════════════════════════════════════════════════╗
    ║                                                                ║
    ║     DATA QUALITY MONITORING SYSTEM                            ║
    ║     Pipeline de Validación y Reporte de Calidad de Datos     ║
    ║                                                                ║
    ║     Version 1.0.0                                             ║
    ║     © 2026 Data Quality Team                                  ║
    ║                                                                ║
    ╚════════════════════════════════════════════════════════════════╝
    """
    print(banner)


def main():
    """Punto de entrada principal"""
    print_banner()
    
    # Crear e ejecutar pipeline
    pipeline = DataQualityPipeline()
    results = pipeline.run()
    
    # Guardar resultados
    pipeline.save_results()
    
    # Retornar código de salida
    if results["metadata"]["status"] == "SUCCESS":
        return 0
    else:
        return 1


# =========================================
# Punto de entrada
# =========================================

if __name__ == "__main__":
    exit_code = main()
    sys.exit(exit_code)
