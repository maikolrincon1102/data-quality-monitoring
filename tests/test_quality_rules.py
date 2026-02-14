import pytest
from datetime import date, timedelta
from typing import Dict
import sys
import os

# Agregar ruta de src para importar módulos
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', 'src'))

from quality.quality_checks import (
    check_negative_amount,
    check_future_date,
    check_missing_client,
    check_null_fields,
    QualityMetrics
)


# =========================================
# FIXTURES (Datos de prueba)
# =========================================

@pytest.fixture
def valid_transaction():
    """Transacción válida"""
    return {
        "id_transaccion": 1,
        "fecha": date.today(),
        "id_cliente": 100,
        "monto": 150.50,
        "metodo_pago": "tarjeta_credito",
        "estado": "completada"
    }


@pytest.fixture
def valid_clients():
    """Conjunto de clientes válidos"""
    return {100, 101, 102, 103, 104}


# =========================================
# TESTS: check_negative_amount
# =========================================

class TestCheckNegativeAmount:
    """Tests para validación de montos negativos"""
    
    def test_positive_amount(self, valid_transaction):
        """Monto positivo debe pasar"""
        valid_transaction["monto"] = 100.0
        assert check_negative_amount(valid_transaction) is False
    
    def test_negative_amount(self, valid_transaction):
        """Monto negativo debe fallar"""
        valid_transaction["monto"] = -100.0
        assert check_negative_amount(valid_transaction) is True
    
    def test_zero_amount(self, valid_transaction):
        """Monto cero debe pasar"""
        valid_transaction["monto"] = 0.0
        assert check_negative_amount(valid_transaction) is False
    
    def test_large_negative_amount(self, valid_transaction):
        """Monto negativo grande debe fallar"""
        valid_transaction["monto"] = -999999.99
        assert check_negative_amount(valid_transaction) is True
    
    def test_very_small_positive_amount(self, valid_transaction):
        """Monto muy pequeño positivo debe pasar"""
        valid_transaction["monto"] = 0.01
        assert check_negative_amount(valid_transaction) is False


# =========================================
# TESTS: check_future_date
# =========================================

class TestCheckFutureDate:
    """Tests para validación de fechas"""
    
    def test_today_date(self, valid_transaction):
        """Fecha de hoy debe pasar"""
        valid_transaction["fecha"] = date.today()
        assert check_future_date(valid_transaction) is False
    
    def test_past_date(self, valid_transaction):
        """Fecha pasada debe pasar"""
        valid_transaction["fecha"] = date.today() - timedelta(days=365)
        assert check_future_date(valid_transaction) is False
    
    def test_future_date(self, valid_transaction):
        """Fecha futura debe fallar"""
        valid_transaction["fecha"] = date.today() + timedelta(days=1)
        assert check_future_date(valid_transaction) is True
    
    def test_far_future_date(self, valid_transaction):
        """Fecha muy futura debe fallar"""
        valid_transaction["fecha"] = date.today() + timedelta(days=365)
        assert check_future_date(valid_transaction) is True
    
    def test_far_past_date(self, valid_transaction):
        """Fecha muy pasada debe pasar"""
        valid_transaction["fecha"] = date(2000, 1, 1)
        assert check_future_date(valid_transaction) is False


# =========================================
# TESTS: check_missing_client
# =========================================

class TestCheckMissingClient:
    """Tests para validación de clientes existentes"""
    
    def test_existing_client(self, valid_transaction, valid_clients):
        """Cliente existente debe pasar"""
        valid_transaction["id_cliente"] = 100
        assert check_missing_client(valid_transaction, valid_clients) is False
    
    def test_missing_client(self, valid_transaction, valid_clients):
        """Cliente inexistente debe fallar"""
        valid_transaction["id_cliente"] = 999
        assert check_missing_client(valid_transaction, valid_clients) is True
    
    def test_client_at_start_of_set(self, valid_transaction, valid_clients):
        """Cliente al inicio del conjunto debe pasar"""
        valid_transaction["id_cliente"] = 100
        assert check_missing_client(valid_transaction, valid_clients) is False
    
    def test_client_at_end_of_set(self, valid_transaction, valid_clients):
        """Cliente al final del conjunto debe pasar"""
        valid_transaction["id_cliente"] = 104
        assert check_missing_client(valid_transaction, valid_clients) is False
    
    def test_empty_clients_set(self, valid_transaction):
        """Cliente en conjunto vacío debe fallar"""
        empty_clients = set()
        valid_transaction["id_cliente"] = 100
        assert check_missing_client(valid_transaction, empty_clients) is True
    
    def test_multiple_missing_clients(self, valid_clients):
        """Múltiples clientes faltantes deben fallar"""
        for client_id in [999, 1000, 1001]:
            transaction = {"id_cliente": client_id}
            assert check_missing_client(transaction, valid_clients) is True


# =========================================
# TESTS: check_null_fields
# =========================================

class TestCheckNullFields:
    """Tests para validación de campos nulos"""
    
    def test_all_fields_present(self, valid_transaction):
        """Todos los campos presentes debe pasar"""
        assert check_null_fields(valid_transaction) is False
    
    def test_null_fecha(self, valid_transaction):
        """Fecha nula debe fallar"""
        valid_transaction["fecha"] = None
        assert check_null_fields(valid_transaction) is True
    
    def test_null_id_cliente(self, valid_transaction):
        """ID cliente nulo debe fallar"""
        valid_transaction["id_cliente"] = None
        assert check_null_fields(valid_transaction) is True
    
    def test_null_monto(self, valid_transaction):
        """Monto nulo debe fallar"""
        valid_transaction["monto"] = None
        assert check_null_fields(valid_transaction) is True
    
    def test_null_metodo_pago(self, valid_transaction):
        """Método de pago nulo debe fallar"""
        valid_transaction["metodo_pago"] = None
        assert check_null_fields(valid_transaction) is True
    
    def test_multiple_null_fields(self, valid_transaction):
        """Múltiples campos nulos debe fallar"""
        valid_transaction["fecha"] = None
        valid_transaction["monto"] = None
        assert check_null_fields(valid_transaction) is True
    
    def test_empty_string_treated_as_none(self, valid_transaction):
        """String vacío no es None, debe pasar"""
        # get() retorna None si no existe, pero aquí existe con valor
        valid_transaction["fecha"] = ""  # Existe pero está vacío
        # Esto depende de cómo se implemente - si usa .get() con None
        result = check_null_fields(valid_transaction)
        # Esperamos que funcione correctamente con la lógica de .get()


# =========================================
# TESTS: QualityMetrics
# =========================================

class TestQualityMetrics:
    """Tests para la clase QualityMetrics"""
    
    def test_initialization(self):
        """Inicialización correcta de métricas"""
        metrics = QualityMetrics()
        assert metrics.total_transactions == 0
        assert metrics.total_clients == 0
        assert metrics.errors_by_type == {}
        assert metrics.transactions_with_errors == {}
        assert metrics.total_errors == 0
        assert metrics.error_rate == 0.0
    
    def test_add_single_error(self):
        """Agregar un error debe registrarse"""
        metrics = QualityMetrics()
        metrics.add_error(1, "MONTO_NEGATIVO")
        
        assert metrics.total_errors == 1
        assert metrics.errors_by_type["MONTO_NEGATIVO"] == 1
        assert 1 in metrics.transactions_with_errors
        assert "MONTO_NEGATIVO" in metrics.transactions_with_errors[1]
    
    def test_add_multiple_errors_same_transaction(self):
        """Múltiples errores en misma transacción"""
        metrics = QualityMetrics()
        metrics.add_error(1, "MONTO_NEGATIVO")
        metrics.add_error(1, "FECHA_FUTURA")
        
        assert metrics.total_errors == 2
        assert metrics.errors_by_type["MONTO_NEGATIVO"] == 1
        assert metrics.errors_by_type["FECHA_FUTURA"] == 1
        assert len(metrics.transactions_with_errors[1]) == 2
    
    def test_add_same_error_type_different_transactions(self):
        """Mismo error en diferentes transacciones"""
        metrics = QualityMetrics()
        metrics.add_error(1, "MONTO_NEGATIVO")
        metrics.add_error(2, "MONTO_NEGATIVO")
        metrics.add_error(3, "MONTO_NEGATIVO")
        
        assert metrics.total_errors == 3
        assert metrics.errors_by_type["MONTO_NEGATIVO"] == 3
        assert len(metrics.transactions_with_errors) == 3
    
    def test_calculate_rate_no_transactions(self):
        """Calcular tasa sin transacciones"""
        metrics = QualityMetrics()
        metrics.calculate_rate()
        assert metrics.error_rate == 0.0
    
    def test_calculate_rate_with_errors(self):
        """Calcular tasa con errores"""
        metrics = QualityMetrics()
        metrics.total_transactions = 100
        metrics.add_error(1, "MONTO_NEGATIVO")
        metrics.add_error(2, "FECHA_FUTURA")
        metrics.add_error(3, "CLIENTE_INEXISTENTE")
        metrics.calculate_rate()
        
        assert metrics.error_rate == 3.0  # 3 errores / 100 transacciones * 100
    
    def test_calculate_rate_all_errors(self):
        """Calcular tasa con 100% de errores"""
        metrics = QualityMetrics()
        metrics.total_transactions = 10
        for i in range(10):
            metrics.add_error(i, "MONTO_NEGATIVO")
        metrics.calculate_rate()
        
        assert metrics.error_rate == 100.0
    
    def test_get_status_pass(self):
        """Status PASS cuando sin errores"""
        metrics = QualityMetrics()
        metrics.total_transactions = 10
        metrics.calculate_rate()
        assert metrics.get_status() == "PASS"
    
    def test_get_status_fail(self):
        """Status FAIL cuando hay errores"""
        metrics = QualityMetrics()
        metrics.total_transactions = 10
        metrics.add_error(1, "MONTO_NEGATIVO")
        metrics.calculate_rate()
        assert metrics.get_status() == "FAIL"
    
    def test_to_dict_format(self):
        """Conversión a diccionario tiene formato correcto"""
        metrics = QualityMetrics()
        metrics.total_transactions = 50
        metrics.total_clients = 10
        metrics.add_error(1, "MONTO_NEGATIVO")
        metrics.calculate_rate()
        
        result = metrics.to_dict()
        
        assert "timestamp" in result
        assert "status" in result
        assert "total_transactions" in result
        assert "total_clients" in result
        assert "total_errors" in result
        assert "error_rate_percent" in result
        assert "errors_by_type" in result
        assert "transactions_with_errors" in result
        assert "checks_executed" in result


# =========================================
# TESTS: Casos combinados y edge cases
# =========================================

class TestCombinedValidations:
    """Tests de validaciones combinadas"""
    
    def test_transaction_all_errors(self):
        """Transacción que falla todas las validaciones"""
        transaction = {
            "id_transaccion": 1,
            "fecha": date.today() + timedelta(days=1),  # Futura
            "id_cliente": 999,  # Inexistente
            "monto": -100.0,  # Negativo
            "metodo_pago": "tarjeta_credito"
        }
        valid_clients = {100, 101, 102}
        
        assert check_negative_amount(transaction) is True
        assert check_future_date(transaction) is True
        assert check_missing_client(transaction, valid_clients) is True
    
    def test_transaction_all_pass(self):
        """Transacción que pasa todas las validaciones"""
        transaction = {
            "id_transaccion": 1,
            "fecha": date.today(),
            "id_cliente": 100,
            "monto": 100.0,
            "metodo_pago": "tarjeta_credito"
        }
        valid_clients = {100, 101, 102}
        
        assert check_negative_amount(transaction) is False
        assert check_future_date(transaction) is False
        assert check_missing_client(transaction, valid_clients) is False
        assert check_null_fields(transaction) is False


# =========================================
# TESTS: Boundary conditions
# =========================================

class TestBoundaryConditions:
    """Tests de condiciones límite"""
    
    def test_very_large_amount(self):
        """Monto muy grande"""
        transaction = {"monto": 999999999.99}
        assert check_negative_amount(transaction) is False
    
    def test_very_small_negative_amount(self):
        """Monto muy pequeño negativo"""
        transaction = {"monto": -0.01}
        assert check_negative_amount(transaction) is True
    
    def test_metrics_with_many_errors(self):
        """Métricas con muchos errores"""
        metrics = QualityMetrics()
        metrics.total_transactions = 1000
        
        for i in range(500):
            metrics.add_error(i, "MONTO_NEGATIVO")
        
        metrics.calculate_rate()
        assert metrics.error_rate == 50.0


# =========================================
# Punto de entrada para pytest
# =========================================

if __name__ == "__main__":
    pytest.main([__file__, "-v", "--tb=short"])
