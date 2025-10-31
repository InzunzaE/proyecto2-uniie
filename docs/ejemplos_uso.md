# Ejemplos de Uso - Proyecto 2

Esta guía proporciona ejemplos prácticos y casos de uso reales para ejecutar los scripts del proyecto.

---

## 📋 Caso de Uso 1: Primera Ejecución Completa

### Escenario
Tienes un archivo Excel con 500 URLs de artículos académicos y quieres extraer todos los correos electrónicos.

### Pasos

#### 1. Preparar el Entorno
```bash
# Clonar o descargar el repositorio
cd proyecto2-uniie

# Crear entorno virtual
python -m venv .venv

# Activar entorno (Windows)
.venv\Scripts\activate

# Activar entorno (Linux/Mac)
source .venv/bin/activate

# Instalar dependencias
pip install -r requirements.txt
```

#### 2. Preparar Datos de Entrada
```bash
# Copiar tu archivo Excel a la carpeta data/
# Asegúrate que tenga una columna llamada "article_url"
cp tu_archivo.xlsx data/LinksEjemplos.xlsx
```

#### 3. Ejecutar Web Scraping (Primera vez)
```bash
python scripts/WebScrapin_PDFs.py
```

**Salida esperada:**
```
📄 Ejecutando scraping del índice 0 al 20
Hilo ThreadPoolExecutor-0_0 abriendo: https://revista.com/article/123
Hilo ThreadPoolExecutor-0_1 abriendo: https://revista.com/article/124
...
Hilo ThreadPoolExecutor-0_0 finalizado.
Hilo ThreadPoolExecutor-0_1 finalizado.

Todos los PDFs encontrados:
https://revista.com/article/123/pdf
https://revista.com/article/124/pdf
...

✅ Archivo guardado correctamente como PDFS_CORREOS.csv
✅ Rango actualizado automáticamente para la siguiente ejecución
```

#### 4. Continuar con Más URLs
```bash
# Ejecutar nuevamente para procesar URLs 20-40
python scripts/WebScrapin_PDFs.py

# Y así sucesivamente hasta completar todas las URLs
```

#### 5. Extraer Correos
```bash
python scripts/WS_Correos.py
```

**Salida esperada:**
```
Cargando archivo CSV...
✅ Se cargaron 20 enlaces PDF válidos.

📄 Procesando (1/20): https://revista.com/article/123/pdf
📄 Procesando (2/20): https://revista.com/article/124/pdf
...

✅ Proceso completado. Resultados guardados en: RESULTADOS_CORREOS.xlsx
```

---

## 📋 Caso de Uso 2: Reanudar Scraping Interrumpido

### Escenario
El scraping se detuvo en el índice 40 debido a un error de conexión. Quieres continuar desde donde quedó.

### Solución

El sistema automáticamente recuerda el progreso gracias al archivo `rango.txt`:

```bash
# Simplemente vuelve a ejecutar el script
python scripts/WebScrapin_PDFs.py

# El script leerá rango.txt y continuará desde índice 40
```

**Verificar el progreso actual:**
```bash
# En Windows
type rango.txt

# En Linux/Mac
cat rango.txt

# Salida: 40 (indica que la próxima ejecución procesará desde 40)
```

**Reiniciar desde cero:**
```bash
# Eliminar el archivo de control
rm rango.txt  # Linux/Mac
del rango.txt  # Windows

# La próxima ejecución comenzará desde índice 0
```

---

## 📋 Caso de Uso 3: Procesar Más URLs por Ejecución

### Escenario
Tienes buena conexión a internet y quieres procesar 50 URLs por ejecución en lugar de 20.

### Solución

Editar `WebScrapin_PDFs.py`:

```python
# Línea 63 - ANTES:
end = start + 20

# Línea 63 - DESPUÉS:
end = start + 50
```

Ahora cada ejecución procesará 50 URLs: [0:50], [50:100], [100:150]...

---

## 📋 Caso de Uso 4: Aumentar Velocidad con Más Hilos

### Escenario
Quieres procesar más páginas simultáneamente para reducir el tiempo total.

### Solución

Editar `WebScrapin_PDFs.py`:

```python
# Línea 143 - ANTES:
with ThreadPoolExecutor(max_workers=4) as executor:

# Línea 143 - DESPUÉS:
with ThreadPoolExecutor(max_workers=8) as executor:
```

⚠️ **Advertencia:** Más de 8 hilos puede causar:
- Bloqueos por parte del servidor web
- Alto uso de CPU y memoria
- Errores de timeout

---

## 📋 Caso de Uso 5: Filtrar Solo Correos Válidos

### Escenario
Los resultados incluyen algunos patrones que no son correos reales (ej: `imagen@2x.png`).

### Solución

Modificar la expresión regular en `WS_Correos.py`:

```python
# Línea 60 - ANTES:
correos = re.findall(r"[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}", texto)

# Línea 60 - DESPUÉS (más estricta):
correos = re.findall(
    r"\b[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.(com|org|edu|net|mx|es|gov)\b", 
    texto
)
```

Esto solo capturará correos con dominios comunes como .com, .edu, .org, etc.

---

## 📋 Caso de Uso 6: Exportar Resultados en Formato CSV

### Escenario
Prefieres trabajar con CSV en lugar de Excel para análisis posterior.

### Solución

Modificar `WS_Correos.py`:

```python
# Línea 81-82 - ANTES:
SALIDA = "RESULTADOS_CORREOS.xlsx"
df_resultados.to_excel(SALIDA, index=False)

# Línea 81-82 - DESPUÉS:
SALIDA = "RESULTADOS_CORREOS.csv"
df_resultados.to_csv(SALIDA, index=False, encoding='utf-8-sig')
```

El parámetro `encoding='utf-8-sig'` asegura compatibilidad con Excel.

---

## 📋 Caso de Uso 7: Ejecutar en Segundo Plano (Linux/Mac)

### Escenario
Quieres que el scraping continúe ejecutándose aunque cierres la terminal.

### Solución

```bash
# Ejecutar en background
nohup python scripts/WebScrapin_PDFs.py > scraping.log 2>&1 &

# Ver el progreso en tiempo real
tail -f scraping.log

# Ver procesos activos
ps aux | grep WebScrapin

# Detener el proceso si es necesario
kill [PID]
```

---

## 📋 Caso de Uso 8: Automatizar con Cron (Linux/Mac)

### Escenario
Quieres que el scraping se ejecute automáticamente cada 6 horas.

### Solución

```bash
# Abrir editor de cron
crontab -e

# Agregar esta línea (ejecutar cada 6 horas)
0 */6 * * * cd /ruta/proyecto2-uniie && /ruta/.venv/bin/python scripts/WebScrapin_PDFs.py >> logs/scraping.log 2>&1

# Verificar tareas programadas
crontab -l
```

---

## 📋 Caso de Uso 9: Procesar Solo PDFs Locales

### Escenario
Ya descargaste los PDFs manualmente y solo quieres extraer correos.

### Solución

Crear un CSV con rutas locales:

```csv
pdf
C:\Descargas\articulo1.pdf
C:\Descargas\articulo2.pdf
C:\Descargas\articulo3.pdf
```

Ejecutar:
```bash
python scripts/WS_Correos.py
```

El script procesará los archivos locales automáticamente.

---

## 📋 Caso de Uso 10: Agregar Barra de Progreso

### Escenario
Quieres visualizar mejor el progreso durante la extracción de correos.

### Solución

Instalar tqdm:
```bash
pip install tqdm
```

Modificar `WS_Correos.py`:

```python
# Agregar import al inicio
from tqdm import tqdm

# Línea 68 - ANTES:
for pdf_path in df["pdf"]:

# Línea 68 - DESPUÉS:
for pdf_path in tqdm(df["pdf"], desc="Extrayendo correos"):
```

**Salida visual:**
```
Extrayendo correos: 45%|████████      | 9/20 [00:23<00:28, 2.58s/it]
```

---

## 🔧 Comandos Útiles con Makefile

Si tienes instalado `make` (incluido en Linux/Mac, disponible en Windows con Git Bash):

```bash
# Ver todos los comandos disponibles
make help

# Instalar dependencias
make install

# Ejecutar scraping
make scrape

# Extraer correos
make extract

# Pipeline completo
make full

# Limpiar archivos temporales
make clean

# Reiniciar progreso
make reset

# Ver información del entorno
make info
```

---

## 🐛 Resolución Rápida de Problemas

### Error: "ChromeDriver version mismatch"
```bash
pip install --upgrade webdriver-manager
```

### Error: "Permission denied" al guardar CSV
```bash
# Cerrar Excel y cualquier programa que use el archivo
# O cambiar el nombre del archivo de salida
```

### Error: "Memory Error" con muchos hilos
```python
# Reducir max_workers a 2 o 3
with ThreadPoolExecutor(max_workers=2) as executor:
```

### Verificar que todo funciona
```bash
# Probar con una URL individual
python -c "
from scripts.WebScrapin_PDFs import scrape_pdf
scrape_pdf('https://ejemplo.com/articulo')
"
```

---

## 📊 Monitoreo de Recursos

### Ver uso de CPU y memoria (Linux/Mac)
```bash
# Mientras el script corre
top -p $(pgrep -f WebScrapin)

# O más amigable con htop
htop -p $(pgrep -f WebScrapin)
```

### Ver uso de recursos (Windows)
```powershell
# Administrador de tareas
tasklist | findstr python
```

---

**Última actualización:** Octubre 2025  
**Mantenido por:** Equipo Proyecto 2 - UNIIE