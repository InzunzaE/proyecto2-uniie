# Mejores Prácticas de Documentación y Desarrollo

## 📝 Guía para Estudiantes del Programa Dual

Este documento complementa la guía oficial de documentación técnica y proporciona recomendaciones específicas basadas en la experiencia del Proyecto 2.

---

## 1. Escritura de Docstrings

### ✅ Buenas Prácticas

```python
def extraer_correos_de_pdf(ruta_pdf):
    """
    Extrae direcciones de correo electrónico de un archivo PDF.
    
    Esta función lee el contenido textual de todas las páginas del PDF
    y aplica una expresión regular para identificar patrones válidos de
    correos electrónicos.
    
    Parámetros:
    -----------
    ruta_pdf : str
        Ruta absoluta o relativa al archivo PDF a procesar
    
    Retorna:
    --------
    list[str] or None
        Lista de correos únicos encontrados. Retorna None si no se
        encuentran correos o si ocurre un error al procesar el archivo.
    
    Excepciones:
    ------------
    FileNotFoundError
        Si el archivo especificado no existe
    fitz.FileDataError
        Si el PDF está corrupto o protegido con contraseña
    
    Ejemplos:
    ---------
    >>> correos = extraer_correos_de_pdf("articulo.pdf")
    >>> print(correos)
    ['autor1@universidad.edu', 'autor2@instituto.org']
    
    Notas:
    ------
    - Los correos duplicados se eliminan automáticamente
    - Se procesan todas las páginas del documento
    - No se extraen correos de imágenes o contenido escaneado
    """
    # Implementación...
```

### ❌ Malas Prácticas

```python
def extraer_correos_de_pdf(ruta_pdf):
    """
    Saca los correos de un pdf
    """
    # Muy vago, no explica cómo ni qué retorna
```

```python
def extraer_correos_de_pdf(ruta_pdf):
    # Sin docstring, solo comentarios sueltos
    # Lee el pdf
    # Busca correos
    # Los devuelve
```

---

## 2. Comentarios en el Código

### ✅ Comentarios que Agregan Valor

```python
# Expresión regular para correos electrónicos según RFC 5322 simplificado
# Acepta: letras, números, puntos, guiones y guiones bajos en la parte local
# Requiere: dominio con al menos 2 caracteres en la extensión
patron = r"[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}"

# Usar conjunto para eliminar duplicados de forma eficiente (O(n))
correos = list(set(re.findall(patron, texto)))

# Esperar 20 segundos para permitir carga de JavaScript dinámico
time.sleep(20)
```

### ❌ Comentarios Innecesarios

```python
# Asignar 5 a la variable x
x = 5

# Imprimir hola mundo
print("Hola mundo")

# Iniciar bucle for
for i in range(10):
    # Incrementar contador
    contador += 1
```

---

## 3. Nombres de Variables

### ✅ Nombres Descriptivos

```python
# Bien
urls_pendientes = []
correos_validos = set()
tiempo_espera_segundos = 20
indice_inicio_scraping = 0

# También aceptable en contextos claros
df_resultados = pd.DataFrame()
max_workers = 4
```

### ❌ Nombres Poco Claros

```python
# Mal
lista1 = []
x = set()
t = 20
i = 0
datos = pd.DataFrame()  # ¿Qué datos?
num = 4  # ¿Número de qué?
```

---

## 4. Manejo de Errores

### ✅ Manejo Específico y Descriptivo

```python
try:
    with fitz.open(ruta_pdf) as pdf:
        texto = pdf[0].get_text()
except FileNotFoundError:
    print(f"❌ Error: No se encontró el archivo {ruta_pdf}")
    return None
except fitz.FileDataError:
    print(f"⚠️ Advertencia: PDF corrupto o protegido - {ruta_pdf}")
    return None
except Exception as e:
    print(f"❌ Error inesperado en {ruta_pdf}: {type(e).__name__}: {e}")
    return None
```

### ❌ Manejo Genérico

```python
try:
    # código
except:
    print("Error")  # ¿Qué error? ¿Dónde?
    pass  # Silenciar errores es peligroso
```

---

## 5. Estructura de Archivos README

### ✅ README Completo y Organizado

```markdown
# Título del Proyecto

## Descripción
[Explicación clara de qué hace el proyecto]

## Requisitos
[Lista de dependencias]

## Instalación
[Pasos específicos]

## Uso
[Ejemplos concretos con comandos]

## Estructura del Proyecto
[Árbol de directorios]

## Errores Comunes
[Tabla con problemas y soluciones]

## Contribuciones
[Cómo colaborar]

## Licencia
[Tipo de licencia]

## Contacto
[Información relevante]
```

### ❌ README Incompleto

```markdown
# Mi Proyecto

Este es mi proyecto.

## Instalación
pip install -r requirements.txt

## Uso
Ejecuta el script.
```

---

## 6. Organización de Imports

### ✅ Imports Ordenados y Agrupados

```python
# 1. Librerías estándar de Python
import os
import re
import time
from typing import List, Optional

# 2. Librerías de terceros
import pandas as pd
import fitz
from selenium import webdriver
from selenium.webdriver.common.by import By

# 3. Módulos locales del proyecto
from utils.helpers import limpiar_texto
from config.settings import RUTA_BASE
```

### ❌ Imports Desordenados

```python
from selenium import webdriver
import os
import pandas as pd
import re
from selenium.webdriver.common.by import By
import time
import fitz
```

---

## 7. Funciones: Un Propósito, Un Nombre

### ✅ Funciones con Responsabilidad Única

```python
def cargar_pdf(ruta):
    """Abre un archivo PDF y retorna el objeto documento."""
    return fitz.open(ruta)

def extraer_texto(pdf_documento):
    """Extrae todo el texto de un documento PDF."""
    texto = ""
    for pagina in pdf_documento:
        texto += pagina.get_text()
    return texto

def buscar_correos(texto):
    """Busca correos electrónicos en un texto usando regex."""
    patron = r"[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}"
    return list(set(re.findall(patron, texto)))

def extraer_correos_de_pdf(ruta_pdf):
    """Orquesta el proceso completo de extracción."""
    pdf = cargar_pdf(ruta_pdf)
    texto = extraer_texto(pdf)
    correos = buscar_correos(texto)
    pdf.close()
    return correos
```

### ❌ Funciones que Hacen Demasiado

```python
def procesar_todo(ruta, output, formato, validar, limpiar):
    """Hace muchas cosas diferentes..."""
    # 200 líneas de código mezclado
    # Difícil de entender y mantener
```

---

## 8. Uso de Constantes

### ✅ Constantes Definidas al Inicio

```python
# Configuración global del script
TIEMPO_ESPERA_CARGA = 20  # segundos
MAX_HILOS_PARALELOS = 4
URLS_POR_EJECUCION = 20
ARCHIVO_CONTROL = "rango.txt"

# Patrones de expresiones regulares
PATRON_EMAIL = r"[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}"
PATRON_ORCID = r"\d{4}-\d{4}-\d{4}-\d{3}[0-9X]"

# Rutas de archivos
RUTA_ENTRADA = "data/LinksEjemplos.xlsx"
RUTA_SALIDA = "data/PDFS_CORREOS.csv"
```

### ❌ Números Mágicos en el Código

```python
time.sleep(20)  # ¿Por qué 20?
end = start + 20  # ¿Por qué 20?
ThreadPoolExecutor(max_workers=4)  # ¿Por qué 4?
```

---

## 9. Logging vs Print

### ✅ Sistema de Logging Profesional

```python
import logging

# Configurar logging al inicio del script
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s',
    handlers=[
        logging.FileHandler('scraping.log'),
        logging.StreamHandler()
    ]
)

logger = logging.getLogger(__name__)

# Usar en el código
logger.info(f"Procesando URL: {url}")
logger.warning(f"PDF no encontrado: {ruta_pdf}")
logger.error(f"Error al procesar: {e}")
logger.debug(f"Correos encontrados: {len(correos)}")
```

### ❌ Print Statements Desorganizados

```python
print("empezando...")
print(url)
print("Error!")
print("terminado")
```

---

## 10. Validación de Entrada

### ✅ Validar Antes de Procesar

```python
def extraer_correos_de_pdf(ruta_pdf):
    """Extrae correos con validación robusta."""
    
    # Validación 1: Verificar que se proporcionó una ruta
    if not ruta_pdf:
        raise ValueError("Se debe proporcionar una ruta de archivo")
    
    # Validación 2: Verificar que el archivo existe
    if not os.path.exists(ruta_pdf):
        raise FileNotFoundError(f"No existe el archivo: {ruta_pdf}")
    
    # Validación 3: Verificar que es un PDF
    if not ruta_pdf.lower().endswith('.pdf'):
        raise ValueError(f"El archivo debe ser PDF: {ruta_pdf}")
    
    # Validación 4: Verificar que es legible
    if not os.access(ruta_pdf, os.R_OK):
        raise PermissionError(f"No hay permisos de lectura: {ruta_pdf}")
    
    # Proceder con la extracción
    # ...
```

### ❌ Sin Validación

```python
def extraer_correos_de_pdf(ruta_pdf):
    pdf = fitz.open(ruta_pdf)  # ¿Y si ruta_pdf es None o inválida?
    # ...
```

---

## 11. Documentación de Decisiones Técnicas

### ✅ Explicar el "Por Qué"

```python
# Se usa ThreadPoolExecutor en lugar de multiprocessing porque:
# 1. El cuello de botella es I/O (red), no CPU
# 2. Los threads comparten memoria (menos overhead)
# 3. Selenium no es thread-safe con procesos múltiples
# Referencia: https://docs.python.org/3/library/concurrent.futures.html
with ThreadPoolExecutor(max_workers=4) as executor:
    # ...

# Se usa PyMuPDF (fitz) en lugar de PyPDF2 porque:
# 1. Es 3-5x más rápido en extracción de texto
# 2. Maneja mejor PDFs con encoding especial
# 3. Tiene mejor soporte para PDFs modernos
# Benchmark: https://github.com/pymupdf/PyMuPDF-performance
```

### ❌ Código Sin Contexto

```python
with ThreadPoolExecutor(max_workers=4) as executor:
    # ...
```

---

## 12. Commits de Git Descriptivos

### ✅ Mensajes Claros y Estructurados

```bash
# Formato: tipo(alcance): descripción breve

git commit -m "feat(scraping): agregar sistema de reintentos para URLs fallidas"

git commit -m "fix(email-extraction): corregir regex para dominios con guiones"

git commit -m "docs(readme): agregar sección de troubleshooting"

git commit -m "refactor(core): extraer lógica de scroll a función separada"

git commit -m "test(email): agregar casos de prueba para correos internacionales"
```

**Tipos comunes:**
- `feat`: Nueva funcionalidad
- `fix`: Corrección de bug
- `docs`: Documentación
- `refactor`: Mejora de código sin cambiar funcionalidad
- `test`: Agregar o modificar pruebas
- `chore`: Tareas de mantenimiento

### ❌ Mensajes Vagos

```bash
git commit -m "cambios"
git commit -m "fix"
git commit -m "actualización"
git commit -m "asdfasdf"
```

---

## 13. Versionado Semántico

### ✅ Usar Versionado Consistente

```
MAJOR.MINOR.PATCH

Ejemplos:
1.0.0 - Versión inicial estable
1.1.0 - Agregar extracción de ORCID (nueva funcionalidad)
1.1.1 - Corregir bug en regex de correos (parche)
2.0.0 - Cambiar de CSV a base de datos (cambio incompatible)
```

**Reglas:**
- **MAJOR**: Cambios incompatibles con versiones anteriores
- **MINOR**: Nueva funcionalidad compatible
- **PATCH**: Correcciones de bugs

### Mantener CHANGELOG.md

```markdown
# Changelog

## [1.1.1] - 2025-10-28
### Fixed
- Corrección en regex que capturaba falsos positivos
- Error al procesar PDFs con acentos en la ruta

## [1.1.0] - 2025-10-20
### Added
- Sistema de reintentos automáticos
- Barra de progreso con tqdm

## [1.0.0] - 2025-10-15
### Added
- Versión inicial del sistema de scraping
- Extracción básica de correos electrónicos
```

---

## 14. Testing y Validación

### ✅ Incluir Casos de Prueba

```python
# test_email_extraction.py
import pytest
from scripts.WS_Correos import extraer_correos_de_pdf

def test_extraccion_correos_validos():
    """Verifica que se extraigan correos válidos correctamente."""
    # Crear PDF de prueba con correos conocidos
    correos = extraer_correos_de_pdf("tests/fixtures/muestra.pdf")
    
    assert "autor@universidad.edu" in correos
    assert len(correos) == 3

def test_manejo_pdf_corrupto():
    """Verifica que se maneje correctamente un PDF corrupto."""
    resultado = extraer_correos_de_pdf("tests/fixtures/corrupto.pdf")
    
    assert resultado is None

def test_pdf_sin_correos():
    """Verifica comportamiento cuando no hay correos."""
    correos = extraer_correos_de_pdf("tests/fixtures/sin_correos.pdf")
    
    assert correos is None or len(correos) == 0
```

**Ejecutar pruebas:**
```bash
pytest tests/ -v --cov=scripts
```

---

## 15. Seguridad y Datos Sensibles

### ✅ Nunca Subir Información Sensible

**Usar variables de entorno:**
```python
# config.py
import os
from dotenv import load_dotenv

load_dotenv()

# Cargar credenciales de forma segura
API_KEY = os.getenv("API_KEY")
DATABASE_URL = os.getenv("DATABASE_URL")
```

**Archivo .env (NO subir a Git):**
```bash
# .env
API_KEY=tu_clave_secreta_aqui
DATABASE_URL=postgresql://usuario:password@localhost/db
```

**Agregar a .gitignore:**
```bash
# .gitignore
.env
secrets.json
*.key
config_local.py
```

### ❌ Credenciales en el Código

```python
# ¡NUNCA HACER ESTO!
API_KEY = "sk-1234567890abcdef"
password = "mi_password_123"
```

---

## 16. Optimización de Performance

### ✅ Perfilar Antes de Optimizar

```python
import time
from functools import wraps

def medir_tiempo(func):
    """Decorador para medir tiempo de ejecución."""
    @wraps(func)
    def wrapper(*args, **kwargs):
        inicio = time.time()
        resultado = func(*args, **kwargs)
        fin = time.time()
        print(f"{func.__name__} tardó {fin-inicio:.2f} segundos")
        return resultado
    return wrapper

@medir_tiempo
def extraer_correos_de_pdf(ruta_pdf):
    # ...
```

**Usar herramientas de profiling:**
```bash
# Perfilar memoria
python -m memory_profiler scripts/WS_Correos.py

# Perfilar CPU
python -m cProfile -o output.prof scripts/WebScrapin_PDFs.py
```

---

## 17. Documentación Visual

### ✅ Incluir Diagramas cuando sea Útil

**Diagrama de flujo en Mermaid:**
```markdown
```mermaid
graph TD
    A[Iniciar] --> B[Leer Excel con URLs]
    B --> C[Verificar rango.txt]
    C --> D[Seleccionar 20 URLs]
    D --> E[Scraping paralelo]
    E --> F[Guardar PDFs en CSV]
    F --> G[Actualizar rango.txt]
    G --> H[Fin]
```
```

**Incluir capturas de pantalla:**
```markdown
## Ejemplo de Salida

![Ejemplo de ejecución](docs/images/ejemplo_ejecucion.png)
```

---

## 18. Checklist de Calidad

### Antes de Considerar Terminado un Script

- [ ] ✅ Tiene docstring completa
- [ ] ✅ Comentarios en secciones complejas
- [ ] ✅ Nombres de variables descriptivos
- [ ] ✅ Manejo robusto de errores
- [ ] ✅ Validación de entradas
- [ ] ✅ README actualizado
- [ ] ✅ requirements.txt correcto
- [ ] ✅ .gitignore configurado
- [ ] ✅ Sin datos sensibles en el código
- [ ] ✅ Probado con casos reales
- [ ] ✅ Sin imports innecesarios
- [ ] ✅ Mensajes de error descriptivos
- [ ] ✅ Logging implementado
- [ ] ✅ Constantes definidas
- [ ] ✅ Funciones con un solo propósito

---

## 19. Recursos de Aprendizaje

### Documentación Oficial
- [PEP 8 - Style Guide](https://peps.python.org/pep-0008/)
- [PEP 257 - Docstrings](https://peps.python.org/pep-0257/)
- [Google Python Style Guide](https://google.github.io/styleguide/pyguide.html)

### Herramientas Útiles
- **Black**: Formateador automático de código
- **Flake8**: Verificador de estilo
- **Pylint**: Analizador estático
- **MyPy**: Verificador de tipos
- **pytest**: Framework de testing

### Libros Recomendados
- "Clean Code" - Robert C. Martin
- "The Pragmatic Programmer" - Hunt & Thomas
- "Python Tricks" - Dan Bader

---

## 20. Principios SOLID para Python

### Single Responsibility (Responsabilidad Única)
✅ Cada función/clase debe tener una sola razón para cambiar

### Open/Closed (Abierto/Cerrado)
✅ Abierto para extensión, cerrado para modificación

### Liskov Substitution (Sustitución de Liskov)
✅ Las clases derivadas deben ser sustituibles por sus clases base

### Interface Segregation (Segregación de Interfaces)
✅ Muchas interfaces específicas son mejores que una general

### Dependency Inversion (Inversión de Dependencias)
✅ Depender de abstracciones, no de implementaciones concretas

---

**Recuerda:** El código se escribe una vez pero se lee muchas veces. Invierte tiempo en hacerlo claro y mantenible.

---

**Creado por:** Equipo Proyecto 2 - UNIIE  
**Última actualización:** Octubre 2025