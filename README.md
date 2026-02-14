# 📊 Data Quality Monitoring System

Sistema de monitoreo y validación de calidad de datos con pipeline automatizado. Carga datos desde CSV, ejecuta validaciones automáticas y genera reportes detallados.

## 📋 Características

- ✅ **Carga automática de datos** desde archivos CSV
- 🔍 **Validaciones de calidad** configurables
- 📊 **Reportes detallados** en CSV, JSON y estadísticas
- 💾 **Almacenamiento en MySQL** para auditoría
- 🏆 **Puntuación de calidad** (0-100 con calificación A-F)
- 📈 **Estadísticas por cliente** y tipo de error
- 🔐 **Seguridad**: Credenciales en variables de entorno (NO hardcodeadas)

---

## 🛠️ Requisitos Previos

Antes de ejecutar el proyecto, asegúrate de tener instalado:

1. **Python 3.8+** (recomendado 3.10+)
   - Descarga desde: https://www.python.org/downloads/

2. **MySQL Community Server 8.0+**
   - Descarga desde: https://dev.mysql.com/downloads/mysql/
   - **Durante la instalación**, recuerda la contraseña que estableces para `root`

3. **Anaconda** (opcional pero recomendado)
   - Descarga desde: https://www.anaconda.com/download

---

## 🚀 Instalación y Configuración - PASO A PASO

### Paso 1: Clonar o descargar el repositorio

```bash
git clone https://github.com/tu-usuario/data-quality-monitoring.git
cd data-quality-monitoring
```

### Paso 2: Crear o activar entorno virtual (Anaconda)

Si usas **Anaconda**:

```bash
# Crear entorno
conda create -n data-quality python=3.10 -y

# Activar entorno
conda activate data-quality
```

Si usas **venv** (Python puro):

```bash
python -m venv venv
# En Windows:
venv\Scripts\activate
# En Linux/Mac:
source venv/bin/activate
```

### Paso 3: Instalar dependencias Python

```bash
pip install -r requirements.txt
```

Las dependencias incluyen:
- `mysql-connector-python` - Conector MySQL
- `pandas` - Procesamiento de datos
- `pytest` - Testing
- `python-dotenv` - Gestión de variables de entorno

### Paso 4: Configurar credenciales de MySQL (⚠️ IMPORTANTE)

**Esta es la parte crítica de seguridad.**

1. En la raíz del proyecto, crea un archivo `.env`:

```bash
# Windows
copy .env.example .env

# Linux/Mac
cp .env.example .env
```

2. Abre el archivo `.env` y reemplaza los valores con TUS credenciales:

```env
DB_HOST=localhost
DB_USER=root
DB_PASSWORD=tu_contraseña_mysql_aqui
DB_NAME=data_quality_monitoring
```

3. **⚠️ IMPORTANTE**: 
   - El archivo `.env` está en `.gitignore` y **NUNCA** será commiteado a Git
   - Cada desarrollador tendrá su propio `.env` con sus credenciales locales
   - Es seguro subir este repositorio a GitHub

### Paso 5: Configurar la Base de Datos MySQL

#### 5A: Verificar que MySQL está corriendo

En **Windows** (abre CMD o PowerShell):

```bash
# Verificar servicio MySQL está activo
Get-Service MySQL*
```

Debería mostrar Status = "Running" (en ejecución).

En **Linux/Mac**:

```bash
mysql --version
```

#### 5B: Crear la base de datos y tablas

Abre **MySQL Command Line Client** o CMD/PowerShell y ejecuta:

**Opción 1: Desde MySQL Client interactivo**

```bash
mysql -u root -p
```

Luego ingresa tu contraseña, y dentro de MySQL ejecuta:

```sql
SOURCE database/schema.sql;
EXIT;
```

**Opción 2: Desde CMD/PowerShell (una sola línea)**

```bash
mysql -u root -ptu_contraseña_aqui < database/schema.sql
```

Esto creará:
- ✅ Base de datos: `data_quality_monitoring`
- ✅ Tabla: `clientes`
- ✅ Tabla: `transacciones` (con clave foránea a clientes)
- ✅ Tabla: `errores_data` (para registrar problemas encontrados)

#### 5C: (Opcional) Cargar datos de prueba

Si quieres datos de ejemplo para probar:

```bash
mysql -u root -ptu_contraseña_aqui data_quality_monitoring < database/seed_data.sql
```

---

## ▶️ Ejecutar el Proyecto

### OPCIÓN 1: Ejecución Principal (Recomendado)

Ejecuta el pipeline completo (carga, validación, reportes):

```bash
python src/main.py
```

### OPCIÓN 2: Ejecutar módulos individuales

**Solo cargar datos desde CSV:**

```bash
python src/ingestion/load_data.py
```

**Solo ejecutar validaciones:**

```bash
python src/quality/quality_checks.py
```

**Solo generar reportes:**

```bash
python src/reporting/generate_report.py
```

---

## 📁 Archivos Generados

Después de ejecutar el proyecto, encontrarás en `data/output/`:

| Archivo | Descripción |
|---------|-------------|
| `reporte_calidad.csv` | Reporte principal con transacciones validadas |
| `reporte_calidad_details.json` | Detalles completos en formato JSON |
| `reporte_calidad_stats.csv` | Estadísticas agregadas por cliente |
| `pipeline_results_YYYYMMDD_HHMMSS.json` | Resultados completos del pipeline |

**Logs** en `logs/pipeline.log`:
- Registro detallado de todas las operaciones
- Errores y advertencias

---

## 📂 Estructura del Proyecto

```
data-quality-monitoring/
├── src/
│   ├── main.py                      # Pipeline principal
│   ├── config/
│   │   └── db_config.py             # Configuración (lee .env)
│   ├── ingestion/
│   │   └── load_data.py             # Carga de CSV a BD
│   ├── quality/
│   │   └── quality_checks.py        # Validaciones de calidad
│   └── reporting/
│       └── generate_report.py       # Generación de reportes
├── database/
│   ├── schema.sql                   # Estructura de tablas
│   └── seed_data.sql                # Datos de prueba (opcional)
├── data/
│   ├── input/
│   │   └── transacciones.csv        # Datos a procesar
│   └── output/                      # Reportes generados
├── logs/                            # Archivos de log
├── tests/
│   └── test_quality_rules.py        # Tests unitarios
├── .env                             # Variables de entorno (NO commitar)
├── .env.example                     # Plantilla de configuración
├── .gitignore                       # Archivos a ignorar en Git
├── requirements.txt                 # Dependencias Python
└── README.md                        # Este archivo
```

---

## 🧪 Ejecutar Tests

Para verificar que todo funciona correctamente:

```bash
pytest tests/ -v
```

O con cobertura de código:

```bash
pytest tests/ --cov=src
```

---

| Validación | Descripción | Tipo |
|-----------|-------------|------|
| MONTO_NEGATIVO | Detecta montos < 0 | Numérica |
| FECHA_FUTURA | Detecta fechas posteriores a hoy | Temporal |
| CLIENTE_INEXISTENTE | Verifica existencia de cliente | Referencial |
| CAMPOS_NULOS | Detecta campos críticos vacíos | Completitud |

## 📊 Calificación de Calidad

La puntuación se calcula como:

```
Calidad = 100 - (Errores / Total Transacciones * 100)
```

**Grados:**
- **A**: 95-100% (Excelente)
- **B**: 80-94% (Muy Bueno)
- **C**: 65-79% (Bueno)
- **D**: 50-64% (Aceptable)
- **F**: < 50% (Requiere atención)

---

## 🔐 Seguridad: Manejo de Credenciales

**Este proyecto implementa las mejores prácticas de seguridad:**

### ✅ Lo que se hace bien:

1. **Variables de entorno** - Las credenciales se leen desde `.env`, no hardcodeadas
2. **Archivo `.gitignore`** - El archivo `.env` nunca será commiteado a Git
3. **Archivo `.env.example`** - Proporciona la estructura sin datos sensibles

### ✅ Instrucciones para el equipo:

Cuando alguien clone el repositorio:

```bash
# 1. Clonar
git clone https://github.com/tu-usuario/data-quality-monitoring.git

# 2. Crear el archivo .env desde el template
cp .env.example .env

# 3. EDITAR .env con sus credenciales locales
# (El archivo .env está protegido y no se subirá a Git)

# 4. Instalar y ejecutar
pip install -r requirements.txt
python src/main.py
```

---

## 📝 Reportes generados

### 1. reporte_calidad.csv
Resumen ejecutivo con:
- Total de transacciones y errores
- Desglose por tipo de error
- Listado de transacciones con problemas

### 2. reporte_calidad_details.json
Datos estructurados para integración con otros sistemas.

### 3. reporte_calidad_stats.csv
Estadísticas por cliente (TOP 10 con más errores).

## 📜 Logs

Todos los eventos se registran en `logs/pipeline.log` con:
- Timestamp
- Nivel (INFO, ERROR, WARNING)
- Mensaje descriptivo

---

## 🐛 Troubleshooting (Solución de Problemas)

### Error: "mysql: command not found"

**Solución**: MySQL no está en PATH. Usa la ruta completa:

```bash
"C:\Program Files\MySQL\MySQL Server 9.2\bin\mysql.exe" -u root -p
```

### Error: "Cannot connect to MySQL"

**Verificar:**
1. MySQL está corriendo: `Get-Service MySQL*` (Windows)
2. Credenciales en `.env` son correctas
3. Base de datos existe: `SHOW DATABASES;`

### Error: "Foreign key constraint fails"

**Causa**: Falta cargar tabla de clientes.

**Solución**:
```bash
mysql -u root -ptu_contraseña data_quality_monitoring < database/seed_data.sql
```

### Error: "ModuleNotFoundError: No module named 'mysql'"

**Solución**: Instala las dependencias:

```bash
pip install -r requirements.txt
```

### Error: ".env no found"

**Solución**: Crea el archivo `.env`:

```bash
copy .env.example .env
# Luego edita .env con tus credenciales
```

---

## 📈 Ejemplo de Salida

```
📈 ESTADÍSTICAS:
  • Transacciones cargadas: 47
  • Tasa de carga: 94.00%

✓ VALIDACIONES:
  • Total transacciones validadas: 47
  • Total errores encontrados: 1
  • Tasa de error: 2.13%

📊 CALIDAD DE DATOS:
  • Puntuación: 97.87/100
  • Calificación: A
  • Transacciones con error: 1

📁 ARCHIVOS GENERADOS:
  ✔ data/output/reporte_calidad.csv
  ✔ data/output/reporte_calidad_details.json
  ✔ data/output/reporte_calidad_stats.csv
```

---

## 📚 Documentación adicional

- [Especificaciones de calidad](docs/data_quality_spec.md)
- [Queries SQL](database/queries.sql)
- [Schema de BD](database/schema.sql)

---

## 👥 Autores

- **Data Quality Team** - 2026

---

**Última actualización**: Febrero 13, 2026  
**Versión**: 1.0.0
