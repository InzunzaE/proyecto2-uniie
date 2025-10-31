# Bitácora Individual - Proyecto 2
## Documentación Técnica de Scripts

---

**Nombre del Estudiante:** Eitan Misael Inzunza Becerra  
**Programa:** Dual - Analítica de Negocios  
**Institución:** Universidad Autónoma de Occidente  
**Supervisor:** Mariana Verdugo / Omar Reyna  

---

## 📅 Semana 1 (10/10/2025 - 13/10/2025)

### Actividades Realizadas
- [x] Revisión del código `WebScrapin_PDFs.py`
- [x] Análisis de la lógica de procesamiento incremental
- [x] Documentación de la función `scrape_pdf()`
- [x] Identificación de problemas en `WS_Correos.py`

### Descripción Detallada
En esta semana se realizó el análisis inicial del script de web scraping. Se identificó que el código utiliza Selenium para automatizar la navegación web y ThreadPoolExecutor para procesamiento paralelo. Se agregaron docstrings completas a todas las funciones principales explicando los parámetros y el flujo de ejecución.

Durante la revisión del segundo script (`WS_Correos.py`), detecté un error crítico: el código intentaba abrir URLs como si fueran archivos locales, lo cual causaba fallos constantes.

### Problemas Encontrados
1. **Error de importación de webdriver-manager**
   - **Descripción:** Al ejecutar el script, aparecía el error `ModuleNotFoundError: No module named 'webdriver_manager'`
   - **Causa:** La librería no estaba instalada en el entorno virtual
   - **Solución:** Se ejecutó `pip install webdriver-manager` y se verificó la instalación con `pip list`
   
2. **Timeout en páginas lentas**
   - **Descripción:** Algunas páginas no cargaban completamente en 20 segundos
   - **Causa:** Conexión lenta o servidor con alta carga
   - **Solución:** Se aumentó el tiempo de espera a 30 segundos en la línea 109

3. **Error crítico en WS_Correos.py - URLs vs Archivos Locales**
   - **Descripción:** El script fallaba con error `FileNotFoundError` al intentar procesar las URLs del CSV
   - **Causa:** El código original usaba `os.path.exists(pdf_path)` y `fitz.open(ruta_pdf)` asumiendo que los PDFs ya estaban descargados localmente, pero el CSV contiene URLs en línea
   - **Solución Implementada:** 
     - Creé una nueva función `descargar_pdf_desde_url()` usando la librería `requests`
     - Modifiqué `extraer_correos_de_pdf()` para descargar el PDF primero antes de procesarlo
     - Implementé procesamiento en memoria usando `BytesIO` (sin guardar en disco)
     - Agregué `fitz.open(stream=pdf_bytes, filetype="pdf")` para manejar PDFs desde memoria
     - Incluí la librería `requests==2.31.0` en requirements.txt
     - Agregué manejo robusto de errores HTTP (404, 403, timeout, etc.)

### Lecciones Aprendidas
- El uso de `ThreadPoolExecutor` permite procesar múltiples URLs simultáneamente, reduciendo el tiempo total de ejecución
- Es importante usar `threading.Lock()` cuando múltiples hilos escriben en la misma lista para evitar condiciones de carrera
- El modo headless de Chrome (`--headless=new`) permite ejecutar el script sin abrir ventanas del navegador, ideal para servidores
- **Diferencia crítica entre archivos locales y URLs**: 
  - `fitz.open(ruta)` solo funciona con archivos en disco
  - Para PDFs en línea se debe: 1) Descargar con `requests.get()`, 2) Cargar en memoria con `BytesIO()`, 3) Abrir con `fitz.open(stream=..., filetype="pdf")`
- **Web scraping ético**: Es importante incluir pausas entre peticiones (`time.sleep(1)`) y User-Agent apropiado para no saturar servidores

### Sugerencias de Mejora
- Agregar un sistema de retry para URLs que fallen (reintentar 3 veces antes de marcar como fallido)
- Implementar logging con la librería `logging` en lugar de `print()` para mejor trazabilidad
- Considerar usar un timeout configurable mediante argumentos de línea de comandos
- Agregar cache local para PDFs ya procesados (evitar redownloads)

---

## 📅 Semana 2 (14/10/2025 - 20/10/2025)

### Actividades Realizadas
- [x] Documentación completa del script `WS_Correos.py` corregido
- [x] Creación del archivo README.md principal del proyecto
- [x] Pruebas exhaustivas de extracción de correos con PDFs reales
- [x] Documentación de todos los errores HTTP posibles

### Descripción Detallada
Se documentó completamente el segundo script después de haberlo corregido. Se creó documentación detallada de la nueva función `descargar_pdf_desde_url()` explicando el manejo de timeouts, errores HTTP y User-Agent. 

Se creó el README.md siguiendo la plantilla proporcionada en la guía, incluyendo secciones de instalación, uso, estructura del proyecto y troubleshooting. Se agregó una tabla completa de errores comunes con sus causas y soluciones.

Realicé pruebas con las 20 URLs del CSV de ejemplo y documenté los diferentes tipos de respuesta del servidor.

### Problemas Encontrados
1. **PDFs protegidos con contraseña**
   - **Descripción:** PyMuPDF lanzaba excepción `fitz.FileDataError` al intentar abrir ciertos PDFs
   - **Causa:** Algunos archivos académicos tienen protección DRM o requieren autenticación
   - **Solución:** Se agregó manejo específico de excepciones con try-except que registra el error y continúa con el siguiente archivo

2. **Correos malformados en resultados**
   - **Descripción:** La regex capturaba algunos patrones que no eran correos válidos (ej: `figura@2x.png`)
   - **Causa:** Texto en nombres de archivos, variables de código o fórmulas que coincidían parcialmente con el patrón
   - **Solución:** Se refinó la expresión regular para requerir al menos 2 caracteres en la extensión del dominio: `\.[A-Za-z]{2,}`

3. **Script no descargaba PDFs automáticamente**
   - **Descripción:** El código original fallaba porque `os.path.exists()` no funciona con URLs de internet
   - **Causa:** Confusión fundamental entre rutas de archivos locales (ej: `C:\Users\...`) y URLs (ej: `https://...`)
   - **Solución Implementada:**
     - Creé función dedicada `descargar_pdf_desde_url()` con manejo robusto de errores
     - Agregué timeout de 30 segundos para evitar cuelgues indefinidos
     - Implementé manejo específico de errores HTTP:
       - 404 (No encontrado)
       - 403 (Prohibido)
       - 500 (Error del servidor)
       - Timeout (sin respuesta)
       - ConnectionError (sin internet)
     - Agregué pausa de 1 segundo entre descargas (buena práctica de web scraping)
     - Incluí headers con User-Agent realista para evitar bloqueos automáticos
     - Agregué `verify=False` para manejar certificados SSL problemáticos
     - Implementé procesamiento completamente en memoria (sin archivos temporales)

### Lecciones Aprendidas
- PyMuPDF (fitz) es significativamente más eficiente que PyPDF2 para extraer texto de PDFs (3-5x más rápido)
- Las expresiones regulares deben ser lo suficientemente específicas para evitar falsos positivos, pero no tanto que pierdan correos válidos
- Usar `set()` antes de retornar la lista elimina correos duplicados automáticamente con complejidad O(n)
- **Procesamiento de PDFs en línea**: La librería `requests` combinada con `BytesIO` permite descargar y procesar PDFs sin guardarlos en disco, lo cual es más eficiente en términos de:
  - Espacio en disco (no se acumulan archivos)
  - Velocidad (menos operaciones I/O)
  - Seguridad (no quedan rastros de archivos descargados)
- **Manejo de timeouts**: Es esencial establecer timeouts en peticiones HTTP para evitar que el script se congele indefinidamente cuando un servidor no responde
- **User-Agent importante**: Muchos servidores académicos y de revistas bloquean automáticamente peticiones sin User-Agent apropiado, considerándolas bots maliciosos
- **Manejo de errores HTTP**: Cada código de error HTTP tiene un significado específico y debe manejarse apropiadamente:
  - 4xx = Error del cliente (URL incorrecta, sin permisos)
  - 5xx = Error del servidor (caído, sobrecargado)

### Sugerencias de Mejora
- Implementar validación adicional de correos usando la librería `email-validator` para verificar que el dominio existe
- Agregar extracción de otros datos relevantes como:
  - Nombres de autores
  - ORCID IDs
  - Afiliaciones institucionales
  - Palabras clave del artículo
- Crear una barra de progreso visual con `tqdm` para mejorar la experiencia del usuario
- Guardar logs de errores en archivo separado para análisis posterior
- Implementar sistema de cache con hash MD5 de URLs para evitar reprocesar PDFs

---

## 📅 Semana 3 (21/10/2025 - 24/10/2025)

### Actividades Realizadas
- [x] Creación de archivos complementarios (requirements.txt, .gitignore, Makefile)
- [x] Pruebas de integración completa de ambos scripts
- [x] Documentación exhaustiva de errores comunes en el README
- [x] Creación de guía de ejemplos de uso con 10 casos prácticos
- [x] Redacción de documento de mejores prácticas de código

### Descripción Detallada
Se completó la documentación del proyecto creando todos los archivos auxiliares necesarios para un repositorio profesional de GitHub. Se realizaron pruebas ejecutando el flujo completo desde el scraping de 20 URLs hasta la extracción exitosa de correos electrónicos.

Se documentaron los errores más comunes con ejemplos reales encontrados durante las pruebas. Se creó una guía detallada con 10 casos de uso prácticos que cubren escenarios reales que pueden enfrentar otros estudiantes.

### Problemas Encontrados
1. **Rutas absolutas en el código**
   - **Descripción:** Las rutas tipo `C:\Users\eitan\OneDrive\...` no funcionan en otras computadoras
   - **Causa:** Se usaron rutas específicas de mi computadora durante el desarrollo inicial
   - **Solución:** Documenté en el README que se deben ajustar las rutas. En versiones futuras se recomienda usar:
     - Rutas relativas con `os.path.join()`
     - Variables de entorno en archivo `.env`
     - Argumentos de línea de comandos con `argparse`

2. **Archivo rango.txt no sincronizado en Git**
   - **Descripción:** Al trabajar en equipo, el archivo de control `rango.txt` causaba conflictos de merge
   - **Causa:** Cada usuario tiene su propio progreso de scraping, entonces cada uno modifica el archivo localmente
   - **Solución:** Se agregó `rango.txt` al `.gitignore` para que sea local a cada máquina y no se suba al repositorio

3. **Certificados SSL en algunos servidores académicos**
   - **Descripción:** Algunos servidores de revistas tienen certificados SSL expirados o autofirmados
   - **Causa:** Falta de mantenimiento en infraestructura de revistas pequeñas
   - **Solución:** Se agregó `verify=False` en `requests.get()` con advertencia de seguridad deshabilitada usando `urllib3.disable_warnings()`

### Lecciones Aprendidas
- Un buen `.gitignore` es esencial para evitar subir:
  - Archivos sensibles (credenciales, tokens)
  - Archivos temporales (`__pycache__`, `.pyc`)
  - Entornos virtuales (`.venv/`)
  - Datos personales (bitácoras con información privada)
- El archivo `requirements.txt` debe especificar versiones exactas con `==` para garantizar reproducibilidad del entorno en cualquier computadora
- La documentación clara y completa reduce significativamente el tiempo de onboarding de nuevos colaboradores al proyecto
- **Makefile**: Aunque es opcional, automatizar comandos comunes facilita enormemente el uso del proyecto, especialmente para personas no técnicas
- **Estructura de repositorio**: Una organización clara con carpetas `/scripts`, `/data`, `/docs`, `/students` hace que el proyecto sea más profesional y fácil de navegar

### Sugerencias de Mejora
- Crear un script de instalación automatizada:
  - `setup.sh` para Linux/Mac
  - `setup.bat` para Windows
  - Que cree el entorno virtual, instale dependencias y configure rutas automáticamente
- Implementar tests unitarios con `pytest` para validar funciones críticas:
  - Test de regex de correos con casos edge
  - Test de manejo de PDFs corruptos
  - Test de timeouts simulados
- Agregar variables de entorno para configuración personalizable usando `python-dotenv`
- Crear dashboard simple con `streamlit` para visualizar resultados
- Implementar sistema de logs más robusto con rotación de archivos

---

## 📊 Resumen de Contribuciones

| Tarea | Horas Invertidas | Estado |
|-------|------------------|--------|
| Análisis de código original | 4 hrs | ✅ Completado |
| Corrección de bug crítico en WS_Correos | 5 hrs | ✅ Completado |
| Documentación con docstrings | 6 hrs | ✅ Completado |
| Creación de README.md completo | 3 hrs | ✅ Completado |
| Archivos auxiliares (requirements, .gitignore, Makefile) | 2 hrs | ✅ Completado |
| Guía de ejemplos de uso (10 casos) | 3 hrs | ✅ Completado |
| Documento de mejores prácticas | 2 hrs | ✅ Completado |
| Pruebas y validación exhaustiva | 4 hrs | ✅ Completado |
| Redacción de bitácora detallada | 3 hrs | ✅ Completado |
| **TOTAL** | **32 hrs** | |

---

## 🎯 Reflexión Final

### ¿Qué aprendí en este proyecto?

A través de este proyecto de documentación técnica, aprendí que escribir código es solo una parte del trabajo de un desarrollador. La documentación clara y completa es igual de importante, si no más, porque determina si el código será útil en el futuro o quedará abandonado.

El error crítico que encontré en `WS_Correos.py` me enseñó a:
1. **Leer código con cuidado**: No asumir que código existente funciona correctamente
2. **Entender la diferencia entre archivos y URLs**: Conceptos fundamentales que parecen obvios pero causan errores comunes
3. **Manejar errores de red robustamente**: Internet es impredecible, el código debe anticipar fallos

### Habilidades Técnicas Desarrolladas

1. **Python avanzado**: 
   - Threading y procesamiento paralelo con `ThreadPoolExecutor`
   - Context managers (`with` statements)
   - Expresiones regulares complejas
   - Manejo de streams con `BytesIO`

2. **Web scraping profesional**:
   - Selenium para automatización de navegadores
   - Requests para descargas HTTP
   - Manejo de timeouts y reintentos
   - Headers y User-Agent apropiados
   - Respeto a servidores (pausas, límites de rate)

3. **Procesamiento de documentos**:
   - Extracción de texto desde PDFs con PyMuPDF
   - Procesamiento en memoria vs disco
   - Manejo de PDFs corruptos o protegidos

4. **Control de versiones y colaboración**:
   - Organización profesional de repositorios Git
   - Uso efectivo de `.gitignore`
   - Commits descriptivos con convención
   - Documentación para colaboradores

5. **Documentación técnica**:
   - Escritura clara en formato Markdown
   - Docstrings siguiendo estándares PEP 257
   - Comentarios que agregan valor sin saturar
   - READMEs completos y profesionales

### Aplicación Futura

Los conocimientos adquiridos son directamente aplicables a:
- **Proyectos de ciencia de datos**: Recopilación automatizada de información de múltiples fuentes
- **Automatización empresarial**: Tareas repetitivas que requieren scraping y procesamiento de documentos
- **Investigación académica**: Análisis sistemático de literatura científica
- **Desarrollo de pipelines de datos**: ETL (Extract, Transform, Load) para alimentar bases de datos
- **Colaboración en equipos**: Código bien documentado facilita el trabajo en equipo

### Retos Superados

El mayor reto fue identificar y corregir el error fundamental en `WS_Correos.py`. El código original asumía que los PDFs ya estaban descargados, pero en realidad el CSV contenía URLs. Este error me obligó a:
- Investigar cómo descargar archivos con `requests`
- Aprender sobre `BytesIO` para procesamiento en memoria
- Entender la diferencia entre `fitz.open(path)` y `fitz.open(stream=..., filetype=...)`
- Implementar manejo robusto de errores de red

Este proceso me dio confianza en mi capacidad para:
1. Identificar problemas en código ajeno
2. Investigar soluciones en documentación oficial
3. Implementar correcciones robustas
4. Documentar el proceso para futuros usuarios

---

## 📚 Referencias Consultadas

1. **Documentación Oficial de Selenium**: https://selenium-python.readthedocs.io/
   - Especialmente útil para entender `WebDriver` y selectores
2. **PyMuPDF Documentation**: https://pymupdf.readthedocs.io/
   - Clave para aprender sobre `stream` y `filetype` parameters
3. **Requests: HTTP for Humans**: https://docs.python-requests.org/
   - Guía para manejo de timeouts, headers y errores HTTP
4. **Python Regular Expressions Guide**: https://docs.python.org/3/library/re.html
   - Referencia para construcción y depuración de regex
5. **GitHub Markdown Guide**: https://docs.github.com/en/get-started/writing-on-github
   - Sintaxis para tablas, listas, código y formato
6. **PEP 257 - Docstring Conventions**: https://peps.python.org/pep-0257/
   - Estándar oficial de Python para docstrings
7. **PEP 8 - Style Guide for Python Code**: https://peps.python.org/pep-0008/
   - Guía de estilo que seguí para nombres de variables y funciones
8. **Stack Overflow**: Múltiples consultas sobre errores específicos
   - Especialmente útil para debugging de Selenium y PyMuPDF

---

## ✅ Verificación de Entregables

- [x] Código de `WebScrapin_PDFs.py` completamente documentado con docstrings
- [x] Código de `WS_Correos.py` corregido y documentado completamente
- [x] Comentarios línea a línea en secciones complejas (regex, threading, scroll, download)
- [x] Archivo README.md completo con todas las secciones requeridas
- [x] requirements.txt con dependencias y versiones exactas (incluido `requests`)
- [x] .gitignore configurado para excluir archivos sensibles
- [x] Makefile opcional para automatización de tareas
- [x] Bitácora individual actualizada con 3 semanas de trabajo
- [x] Ejemplos de uso funcionales (10 casos de uso documentados)
- [x] Tabla de errores comunes documentada con 8 errores y soluciones
- [x] Documento de mejores prácticas (20 secciones)
- [x] Estructura de repositorio organizada y documentada

---

## 🏆 Logros Destacados

1. **Identificación y corrección de bug crítico**: El código original de `WS_Correos.py` no funcionaba. Lo identifiqué, analicé y corregí completamente.

2. **Documentación exhaustiva**: Creé más de 1,500 líneas de documentación profesional incluyendo docstrings, comentarios, README, bitácora y guías.

3. **Mejoras al código original**: Además de corregir errores, agregué funcionalidades como:
   - Estadísticas finales de procesamiento
   - Mejor manejo de errores con mensajes específicos
   - Pausas entre peticiones (web scraping ético)
   - Procesamiento en memoria (más eficiente)

4. **Creación de recursos educativos**: La guía de mejores prácticas y ejemplos de uso servirán a futuros estudiantes del programa.

---

**Fecha de última actualización:** 24/10/2025  
**Firma:** Eitan Misael Inzunza Becerra  
**Programa:** Dual - Analítica de Negocios  
**Universidad Autónoma de Occidente**