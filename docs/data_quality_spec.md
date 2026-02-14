# Especificaciones de Calidad de Datos
# =====================================

## 1. Visión General

El Sistema de Monitoreo de Calidad de Datos valida la integridad, completitud y consistencia de transacciones en tiempo real.

## 2. Dimensiones de Calidad

### 2.1 Completitud
- Todos los campos críticos deben estar presentes
- No se permiten valores NULL en:
  - id_transaccion
  - fecha
  - id_cliente
  - monto
  - metodo_pago

### 2.2 Validez
- **Montos**: Deben ser positivos (>= 0)
- **Fechas**: Deben estar en el pasado o presente (YYYY-MM-DD)
- **Clientes**: Deben existir en tabla `clientes`
- **Métodos de pago**: tarjeta_credito, tarjeta_debito, transferencia, efectivo
- **Estados**: completada, pendiente, cancelada

### 2.3 Consistencia
- Integridad referencial: id_cliente debe existir en tabla clientes
- Formato consistente de datos
- Valores dentro de rangos aceptables

### 2.4 Unicidad
- id_transaccion debe ser único (sin duplicados)

## 3. Reglas de Validación

| Regla | Descripción | Impacto | Severidad |
|-------|-------------|---------|-----------|
| MONTO_NEGATIVO | Monto < 0 | Rechazo | CRÍTICO |
| FECHA_FUTURA | Fecha > hoy | Rechazo | CRÍTICO |
| CLIENTE_INEXISTENTE | id_cliente no existe | Rechazo | ALTO |
| CAMPOS_NULOS | Campos críticos NULL | Rechazo | CRÍTICO |
| MONTO_CERO | Monto = 0 | Advertencia | MEDIO |
| TRANSACCION_DUPLICADA | id_transaccion repetido | Rechazo | CRÍTICO |

## 4. Umbrales de Aceptación

| Métrica | Umbral | Acción |
|---------|--------|--------|
| Tasa de error | < 5% | ACEPTABLE |
| Tasa de error | 5-10% | ADVERTENCIA |
| Tasa de error | > 10% | CRÍTICO |
| Completitud | > 98% | ACEPTABLE |
| Duplicados | 0 | REQUERIDO |

## 5. Calificación de Calidad

```
Score = 100 - (Total Errores / Total Transacciones * 100)
```

### Escala de Calificación
- **A (95-100%)**: Excelente - Pocas o ningún error
- **B (80-94%)**: Bueno - Errores menores, aceptable
- **C (65-79%)**: Aceptable - Errores moderados, requiere atención
- **D (50-64%)**: Deficiente - Errores significativos
- **F (0-49%)**: Crítico - Demasiados errores, requiere intervención inmediata

## 6. Flujo de Validación

```
CSV Input
    ↓
[1. Validación de campos]
    ├─ Campos presentes
    ├─ Tipos de datos correctos
    └─ Rango de valores
    ↓
[2. Validación de negocio]
    ├─ Montos positivos
    ├─ Fechas válidas
    ├─ Clientes existentes
    └─ Métodos de pago válidos
    ↓
[3. Validación de duplicados]
    ├─ id_transaccion único
    └─ Evitar inserciones repetidas
    ↓
[4. Base de Datos]
    ├─ Insertar transacciones válidas
    └─ Registrar errores
    ↓
[5. Reportes]
    ├─ Resumen de errores
    ├─ Estadísticas por cliente
    └─ Calificación final
```

## 7. Formato de Datos

### Tabla: transacciones

| Campo | Tipo | Requerido | Rango/Valores |
|-------|------|-----------|---------------|
| id_transaccion | INT | Sí | 1 - 2,147,483,647 |
| fecha | DATE | Sí | YYYY-MM-DD, <= hoy |
| id_cliente | INT | Sí | Debe existir en tabla clientes |
| monto | DECIMAL(12,2) | Sí | >= 0 |
| metodo_pago | VARCHAR(50) | Sí | Valores predefinidos |
| estado | VARCHAR(20) | Sí | completada, pendiente, cancelada |

## 8. Ejemplos de Validación

### Transacción VÁLIDA ✓
```
id_transaccion: 1001
fecha: 2024-01-15
id_cliente: 1
monto: 150000.00
metodo_pago: tarjeta_credito
estado: completada
```

### Transacción INVÁLIDA ✗
```
id_transaccion: 1002
fecha: 2030-06-01  ← FECHA FUTURA (ERROR)
id_cliente: 999    ← CLIENTE NO EXISTE (ERROR)
monto: -50000.00   ← MONTO NEGATIVO (ERROR)
metodo_pago: tarjeta_credito
estado: completada
```

## 9. Generación de Reportes

### Contenido de Reportes

**CSV: reporte_calidad.csv**
- Resumen ejecutivo
- Total transacciones y errores
- Desglose por tipo de error
- Listado de transacciones problemáticas

**JSON: reporte_calidad_details.json**
- Datos estructurados
- Metadatos de ejecución
- Transacciones con errores detallados

**CSV: reporte_calidad_stats.csv**
- Top 10 clientes con más errores
- Estadísticas de métodos de pago
- Métricas por rango de fecha

## 10. Acciones Correctivas

| Error | Causa Probable | Acción Correctiva |
|-------|----------------|------------------|
| MONTO_NEGATIVO | Error de entrada | Revisar origen, corregir monto |
| FECHA_FUTURA | Error de data, reloj | Verificar fecha, corregir sistema |
| CLIENTE_INEXISTENTE | Base de clientes desactualizada | Sincronizar tabla clientes |
| CAMPOS_NULOS | Datos incompletos en origen | Validar en origen, completar |
| TRANSACCION_DUPLICADA | Procesamiento duplicado | Implementar control de duplicados |

## 11. Mantenimiento

- Limpiar errores antiguos (> 90 días)
- Auditar cambios en tabla clientes
- Monitoreo de SLA de carga
- Reportes automáticos diarios
- Alertas para tasas críticas

## 12. Contacto y Soporte

Para preguntas sobre estas especificaciones, contactar al equipo de Data Quality.

---

**Versión**: 1.0.0
**Fecha**: 2026-02-08
**Autor**: Data Quality Team
