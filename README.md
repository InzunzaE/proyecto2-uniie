# Proyecto 2: Extracción Automatizada de Datos Académicos

## 📋 Descripción General

Sistema automatizado para la extracción de enlaces PDF y correos electrónicos desde revistas académicas en línea. Desarrollado como parte del Proyecto 2 de la Unidad de Investigación e Innovación Educativa (UNIIE) de la Universidad Autónoma de Occidente.

Este proyecto consta de dos componentes principales:
1. **Web Scraping de PDFs**: Extracción automatizada de enlaces a artículos en formato PDF
2. **Extracción de Correos**: Procesamiento de PDFs para identificar direcciones de correo electrónico

---

## 🎯 Propósito

Facilitar la recopilación masiva de información de contacto de investigadores desde publicaciones académicas, permitiendo:
- Identificar autores de artículos científicos
- Construir bases de datos de contactos académicos
- Analizar patrones de colaboración científica
- Automatizar tareas repetitivas de investigación

---

## 🔧 Requisitos del Sistema

### Software Necesario
- **Python**: 3.10 o superior
- **Google Chrome**: Versión actualizada (requerido para Selenium)
- **ChromeDriver**: Se instala automáticamente con webdriver-manager

### Librerías de Python
```
pandas==2.2.2
selenium==4.15.2
webdriver-manager==4.0.1
PyMuPDF==1.23.8
openpyxl==3.1.2
urllib3==2.1.0
requests==2.31.0
```

---

## 📦 Instalación

### 1. Clonar el Repositorio
```bash
git clone https://github.com/tu-usuario/proyecto2-uniie.git
cd proyecto2-uniie
```

### 2. Crear Entorno Virtual (Recomendado)
```bash
# Windows
python -m venv .venv
.venv\Scripts\activate

# Linux/Mac
python3 -m venv .venv
source .venv/bin/activate
```

### 3. Instalar Dependencias
```bash
pip install -r requirements.txt
```

---

## 🚀 Uso del Sistema

### Paso 1: Web Scraping de PDFs

Este script extrae enlaces a archivos PDF desde páginas web de revistas académicas.

```bash
python scripts/WebScrapin_PDFs.py
```

**Características:**
- Procesa 20 URLs por ejecución
- Guarda progreso automáticamente en `rango.txt`
- Ejecuta 4 navegadores en paralelo para mayor velocidad
- Genera archivo `PDFS_CORREOS.csv` con resultados

**Entrada:** 
- Archivo Excel con columna `article_url` conteniendo URLs de artículos

**Salida:**
- `PDFS_CORREOS.csv`: Lista de enlaces directos a PDFs
- `rango.txt`: Archivo de control de progreso (se actualiza automáticamente)

### Paso 2: Extracción de Correos

Este script descarga los PDFs desde las URLs y extrae correos electrónicos.

```bash
python scripts/WS_Correos.py
```

**Características:**
- Descarga PDFs directamente desde URLs (no requiere archivos locales)
- Procesa PDFs en memoria sin guardarlos en disco
- Incluye reintentos automáticos y manejo robusto de errores
- Genera estadísticas detalladas del proceso
- Pausa de 1 segundo entre descargas (buena práctica)

**Entrada:**
- `PDFS_CORREOS.csv`: Archivo generado en el Paso 1 con URLs de PDFs

**Salida:**
- `RESULTADOS_CORREOS.xlsx`: Tabla con URLs, correos extraídos y cantidades

---

## 📂 Estructura del Proyecto

```
proyecto2/
│
├── README.md                          # Este archivo
├── requirements.txt                   # Dependencias del proyecto
├── .gitignore                         # Archivos excluidos del repositorio
│
├── scripts/
│   ├── WebScrapin_PDFs.py            # Script 1: Scraping de enlaces
│   ├── WS_Correos.py                 # Script 2: Extracción de correos
│   └── __init__.py
│
├── data/
│   ├── LinksEjemplos.xlsx            # Entrada: URLs base
│   ├── PDFS_CORREOS.csv              # Salida Script 1
│   ├── RESULTADOS_CORREOS.xlsx       # Salida Script 2
│   └── rango.txt                     # Control de progreso
│
├── docs/
│   ├── Guia_Documentacion_Tecnica.pdf
│   └── ejemplos_uso.md
│
└── students/
    ├── bitacora_estudiante1.pdf
    └── bitacora_estudiante2.pdf
```

---

## ⚙️ Configuración Personalizada

### Modificar Rango de URLs Procesadas

Por defecto, el script procesa 20 URLs por ejecución. Para cambiar esto:

```python
# En WebScrapin_PDFs.py, línea 63
end = start + 20  # Cambiar 20 por el número deseado
```

### Cambiar Número de Hilos Paralelos

```python
# En WebScrapin_PDFs.py, línea 143
with ThreadPoolExecutor(max_workers=4) as executor:  # Cambiar 4 por el número deseado
```

⚠️ **Nota:** Más de 4 hilos puede causar bloqueos por parte de los servidores web.

---

## 🐛 Errores Comunes y Soluciones

| Error | Causa Probable | Solución |
|-------|----------------|----------|
| `FileNotFoundError: LinksEjemplos.xlsx` | Ruta incorrecta del archivo Excel | Verificar que el archivo existe en la carpeta `data/` |
| `SessionNotCreatedException` | Versión de ChromeDriver incompatible | Actualizar Chrome y ejecutar: `pip install --upgrade webdriver-manager` |
| `TimeoutException` | Página web no carga en 20 segundos | Aumentar el valor en `time.sleep(20)` línea 109 |
| `PermissionError al guardar CSV` | Archivo abierto en Excel | Cerrar el archivo antes de ejecutar el script |
| `re.error: nothing to repeat` | Error en expresión regular | Verificar que no falten caracteres de escape `\` |
| `requests.exceptions.Timeout` | PDF tarda más de 30s en descargar | El script continuará con el siguiente PDF |
| `HTTPError 403/404` | URL inválida o recurso no disponible | Verificar que las URLs en el CSV sean correctas |
| `SSL Certificate Error` | Problemas con certificado HTTPS | El script usa `verify=False` para evitar este error |

---

## 📊 Ejemplo de Uso Completo

```bash
# 1. Activar entorno virtual
source .venv/bin/activate  # Linux/Mac
# o
.venv\Scripts\activate  # Windows

# 2. Ejecutar scraping (primera ejecución: índices 0-20)
python scripts/WebScrapin_PDFs.py
# Salida: ✅ Archivo guardado correctamente como PDFS_CORREOS.csv

# 3. Ejecutar scraping nuevamente (segunda ejecución: índices 20-40)
python scripts/WebScrapin_PDFs.py

# 4. Extraer correos de los PDFs descargados
python scripts/WS_Correos.py
# Salida: 
# 📄 Procesando (1/20): https://revista.com/article/123/pdf
#    ✅ Encontrados 3 correo(s)
# ...
# 📊 RESUMEN DE EXTRACCIÓN
# Total de PDFs procesados: 20
# PDFs con correos encontrados: 15
# Total de correos extraídos: 42
# ✅ Proceso completado. Resultados guardados en: RESULTADOS_CORREOS.xlsx
```

---

## 📝 Notas Importantes

- **Procesamiento Incremental**: El archivo `rango.txt` permite pausar y continuar el scraping sin perder progreso
- **Respeto a Servidores**: Se implementan esperas (`time.sleep`) para no sobrecargar los servidores web
- **Limpieza de Datos**: Ambos scripts filtran valores nulos y duplicados automáticamente
- **Thread Safety**: Se utiliza `threading.Lock()` para evitar conflictos al escribir resultados en paralelo

---

## 🤝 Contribuciones

Este proyecto es desarrollado por estudiantes del programa Dual de Analítica de Negocios bajo la supervisión de:
- **Mariana Verdugo** - Supervisora Técnica
- **Omar Reyna** - Supervisor Técnico

Para contribuir:
1. Documentar cambios en tu bitácora individual
2. Agregar docstrings a nuevas funciones
3. Actualizar este README si añades funcionalidades

---

## 📄 Licencia

Proyecto académico de la Unidad de Investigación e Innovación Educativa (UNIIE), Universidad Autónoma de Occidente.

---

## 📧 Contacto

Para dudas o sugerencias sobre este proyecto, contacta a la UNIIE a través de los canales institucionales.

---

## 🔄 Historial de Versiones

### v1.0.0 (24 Octubre 2025)
- ✅ Implementación inicial de web scraping
- ✅ Extracción de correos desde PDFs en línea
- ✅ Sistema de procesamiento incremental
- ✅ Documentación completa del proyecto
- ✅ Corrección de bugs críticos
- ✅ Manejo robusto de errores HTTP

---

**Documentado por:** Eitan Misael Inzunza Becerra  
**Programa:** Dual - Analítica de Negocios  
**Institución:** Universidad Autónoma de Occidente (UAdeO)  
**Periodo del Proyecto:** 10 - 24 Octubre 2025