"""
Script de Web Scraping para Extracción de Enlaces PDF
======================================================
Este script automatiza la extracción de enlaces a archivos PDF desde páginas web
de revistas académicas utilizando Selenium WebDriver. Procesa URLs en bloques
de 20 para facilitar el procesamiento incremental.

Autor: Equipo Técnico - Proyecto 2 UNIIE
Documentado por: Eitan Misael Inzunza Becerra
Fecha: Octubre 2025
"""

# Extracción de URLS con Selenium
import csv
import pandas as pd
import os
import selenium
from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.chrome.service import Service
from webdriver_manager.chrome import ChromeDriverManager
import time
import threading
from threading import Thread
from selenium.webdriver.chrome.options import Options
from urllib.parse import unquote, urlparse, parse_qs
import urllib3
from concurrent.futures import ThreadPoolExecutor, as_completed

# Deshabilitar advertencias de certificados SSL
urllib3.disable_warnings(urllib3.exceptions.InsecureRequestWarning)

# =========================================================================
# CARGA DE DATOS BASE
# =========================================================================

# Cargar archivo Excel con enlaces de artículos académicos
df = pd.read_excel(r"C:\Users\eitan\OneDrive\Documentos\Universidad\ProyectoEmpresarial\LinksEjemplos.xlsx", header=0)
df_p = pd.DataFrame(df)

# Extraer columna de URLs y convertir a lista limpia (sin valores nulos)
all_links = df_p["article_url"].dropna().astype(str).tolist()

# =========================================================================
# SECCIÓN DE AUTOMATIZACIÓN DEL RANGO (EXPLICADO)
# =========================================================================

# Archivo donde se almacena el índice de progreso del scraping
rango_file = "rango.txt"

""" 
Lógica de procesamiento incremental:
- Primera ejecución: No existe "rango.txt" → comienza en índice 0
- Procesa 20 enlaces: [0:20]
- Al finalizar, guarda el valor "20" en rango.txt
- Segunda ejecución: Lee rango.txt (valor=20) → procesa [20:40]
- Guarda "40" y así sucesivamente: 40-60, 60-80, 80-100...

Ventajas:
- Permite pausar y reanudar el scraping sin perder progreso
- Evita reprocesar enlaces ya descargados
- Facilita el manejo de grandes volúmenes de datos
"""

# Verificar si existe el archivo de control de rango
if os.path.exists(rango_file):
    # Leer el índice donde se detuvo la última ejecución
    with open(rango_file, "r") as f:
        start = int(f.read().strip())
else:
    # Primera ejecución: comenzar desde el índice 0
    start = 0

# Calcular el punto final del bloque actual (20 posiciones adelante)
end = start + 20

# Seleccionar el subconjunto de URLs a procesar en esta ejecución
prueba = all_links[start:end]

# Guardar el nuevo índice de inicio para la próxima ejecución
with open(rango_file, "w") as f:
    f.write(str(end))

# Informar al usuario sobre el rango que se está procesando
print(f"📄 Ejecutando scraping del índice {start} al {end}")

# =========================================================================
# CONFIGURACIÓN DEL NAVEGADOR (CHROME HEADLESS)
# =========================================================================

headers = {"User-Agent": "Mozilla/5.0"}

# Opciones de Chrome para ejecución en modo headless (sin interfaz gráfica)
chrome_options = Options()
chrome_options.add_argument("--headless=new")  # Modo sin ventana visible
chrome_options.add_argument("--disable-gpu")  # Desactivar GPU (requerido en algunos sistemas)
chrome_options.add_argument("--no-sandbox")  # Necesario para entornos Docker/Linux
chrome_options.add_argument("--window-size=1920,1080")  # Resolución estándar

# Lista compartida para almacenar resultados de todos los hilos
resultados_totales = []

# Lock para evitar condiciones de carrera al escribir en resultados_totales
lock = threading.Lock()

# =========================================================================
# FUNCIÓN PRINCIPAL DE SCRAPING
# =========================================================================

def scrape_pdf(url):
    """
    Extrae todos los enlaces a archivos PDF de una página web académica.
    
    La función utiliza Selenium para cargar dinámicamente la página completa,
    realiza scroll automático hasta el final, y busca enlaces PDF usando
    múltiples selectores CSS y XPath.
    
    Parámetros:
    -----------
    url : str
        URL de la página del artículo académico a procesar
    
    Retorna:
    --------
    None
        Los resultados se agregan directamente a la lista global resultados_totales
    
    Notas:
    ------
    - Espera 20 segundos para carga inicial de la página
    - Realiza scroll dinámico hasta cargar todo el contenido
    - Busca múltiples clases CSS para compatibilidad con diferentes revistas
    - Usa threading.Lock para escritura segura en lista compartida
    """
    # Crear instancia del navegador Chrome con opciones configuradas
    driver = webdriver.Chrome(options=chrome_options)
    links = []

    # Navegar a la URL objetivo
    driver.get(url)
    print(f"Hilo {threading.current_thread().name} abriendo: {url}")
    
    # Esperar 20 segundos para que la página cargue completamente
    time.sleep(20)

    # Realizar scroll inicial hasta el final de la página
    scrolldown = driver.execute_script("window.scrollTo(0, document.body.scrollHeight);return document.body.scrollHeight;")
    
    # Bucle para seguir haciendo scroll hasta que no haya más contenido por cargar
    match = False
    while not match:
        last_count = scrolldown
        time.sleep(5)  # Esperar a que cargue contenido dinámico
        
        # Volver a hacer scroll y obtener nueva altura
        scrolldown = driver.execute_script("window.scrollTo(0, document.body.scrollHeight);return document.body.scrollHeight;")
        
        # Si la altura no cambió, significa que llegamos al final
        if last_count == scrolldown:
            match = True

    # =====================================================================
    # BÚSQUEDA DE ENLACES PDF CON MÚLTIPLES SELECTORES
    # =====================================================================
    # Se usan 4 selectores diferentes para máxima compatibilidad con distintas revistas
    
    pdfs1 = driver.find_elements(By.CLASS_NAME, "galley-link")  # Selector común en OJS
    pdfs2 = driver.find_elements(By.XPATH, "//a[@class='obj_galley_link']")  # Alternativa OJS
    pdfs3 = driver.find_elements(By.XPATH, "//a[@class='btn btn-primary']")  # Botones Bootstrap
    pdfs4 = driver.find_elements(By.XPATH, "//a[@class='obj_galley_link pdf']")  # Específico PDF

    # Combinar todos los resultados en una sola lista
    pdfs = pdfs1 + pdfs2 + pdfs3 + pdfs4

    # Extraer el atributo href de cada enlace encontrado
    for pdf in pdfs:
        p = pdf.get_attribute('href')
        if p:  # Solo agregar si el href no está vacío
            links.append(p)

    # Cerrar el navegador para liberar recursos
    driver.quit()
    print(f"Hilo {threading.current_thread().name} finalizado.")

    # Agregar resultados a la lista global de forma segura (thread-safe)
    with lock:
        resultados_totales.extend(links)

# =========================================================================
# EJECUCIÓN PRINCIPAL CON PROCESAMIENTO PARALELO
# =========================================================================

if __name__ == "__main__":
    # Usar ThreadPoolExecutor para procesar múltiples URLs simultáneamente
    # max_workers=4 significa que se procesarán hasta 4 páginas al mismo tiempo
    with ThreadPoolExecutor(max_workers=4) as executor:
        # Crear un futuro (future) por cada URL a procesar
        futures = {executor.submit(scrape_pdf, url): url for url in prueba}
        
        # Esperar a que cada tarea se complete
        for future in as_completed(futures):
            url = futures[future]
            try:
                future.result()  # Obtener resultado (o propagar excepción si hubo error)
            except Exception as e:
                print(f"Error en {url}: {e}")

# =========================================================================
# GUARDAR RESULTADOS EN ARCHIVO CSV
# =========================================================================

print("\nTodos los PDFs encontrados:")
for r in resultados_totales:
    print(r)

# Cambiar al directorio de trabajo
os.chdir(r"C:\Users\eitan\OneDrive\Documentos\Universidad\ProyectoEmpresarial")

# Convertir lista de resultados a DataFrame
df_pdfs = pd.DataFrame(resultados_totales)

# Guardar en archivo CSV con encabezados e índices
df_pdfs.to_csv('PDFS_CORREOS.csv', header=True, index=True)

print("\n✅ Archivo guardado correctamente como PDFS_CORREOS.csv")
print("✅ Rango actualizado automáticamente para la siguiente ejecución")