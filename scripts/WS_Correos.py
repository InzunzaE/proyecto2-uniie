"""
Script de Extracción de Correos Electrónicos desde PDFs en Línea
==================================================================
Este script descarga archivos PDF académicos desde URLs y extrae direcciones 
de correo electrónico utilizando expresiones regulares. Lee las URLs desde 
un archivo CSV generado previamente y guarda los resultados en formato Excel.

Autor: Equipo Técnico - Proyecto 2 UNIIE
Documentado por: Eitan Misael Inzunza Becerra
Periodo: 10 - 24 Octubre 2025
"""

import pandas as pd
import re
import fitz  # PyMuPDF - Biblioteca para manipulación de archivos PDF
import os
import requests
from io import BytesIO
import time

# =========================================================================
# CONFIGURACIÓN DE RUTAS
# =========================================================================

# Ruta al archivo CSV generado por el script de web scraping
RUTA = r"C:\Users\eitan\OneDrive\Documentos\Universidad\ProyectoEmpresarial\PDFS_CORREOS.csv"

# Timeout para descargas de PDFs (en segundos)
TIMEOUT_DESCARGA = 30

# User-Agent para evitar bloqueos por parte de servidores
HEADERS = {
    'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36'
}

# =========================================================================
# PASO 1: CARGA Y LIMPIEZA DE DATOS
# =========================================================================

print("Cargando archivo CSV...")

# Leer archivo CSV (primera columna es índice, segunda son las URLs)
df = pd.read_csv(RUTA)

# Identificar la columna que contiene las URLs
# Puede ser la columna 0 o la segunda columna según el formato
if df.shape[1] == 1:
    df.columns = ["pdf"]
else:
    # Si hay índice en la primera columna, usar la segunda
    df = df.iloc[:, [1]]
    df.columns = ["pdf"]

# Limpiar espacios en blanco al inicio y final de cada valor
df["pdf"] = df["pdf"].astype(str).str.strip()

# Filtrar filas que tienen valores vacíos o solo espacios
df = df[df["pdf"].str.len() > 0]

# Eliminar duplicados
df = df.drop_duplicates(subset=["pdf"])

print(f"✅ Se cargaron {len(df)} enlaces PDF válidos.\n")

# =========================================================================
# PASO 2: FUNCIÓN PARA DESCARGAR PDF DESDE URL
# =========================================================================

def descargar_pdf_desde_url(url):
    """
    Descarga un archivo PDF desde una URL y lo carga en memoria.
    
    Esta función realiza una petición HTTP GET para descargar el contenido
    de un PDF desde una URL y lo retorna como un objeto BytesIO que puede
    ser procesado por PyMuPDF sin necesidad de guardarlo en disco.
    
    Parámetros:
    -----------
    url : str
        URL completa del archivo PDF a descargar
    
    Retorna:
    --------
    BytesIO or None
        Objeto BytesIO con el contenido del PDF si la descarga es exitosa.
        Retorna None si hay error en la descarga.
    
    Manejo de Errores:
    ------------------
    - Timeout si el servidor no responde en 30 segundos
    - ConnectionError si hay problemas de red
    - HTTPError si el servidor retorna código de error (404, 500, etc.)
    
    Notas:
    ------
    - Se incluye User-Agent para evitar bloqueos por parte de servidores
    - El contenido se mantiene en memoria (no se guarda en disco)
    - Se verifica que la respuesta tenga código 200 (OK)
    """
    try:
        # Realizar petición HTTP GET con timeout de 30 segundos
        response = requests.get(url, headers=HEADERS, timeout=TIMEOUT_DESCARGA, verify=False)
        
        # Verificar que la respuesta sea exitosa (código 200)
        response.raise_for_status()
        
        # Retornar contenido como objeto BytesIO (PDF en memoria)
        return BytesIO(response.content)
        
    except requests.exceptions.Timeout:
        print(f"   ⏱️ Timeout: El servidor tardó más de {TIMEOUT_DESCARGA}s en responder")
        return None
    except requests.exceptions.ConnectionError:
        print(f"   🌐 Error de conexión: No se pudo conectar al servidor")
        return None
    except requests.exceptions.HTTPError as e:
        print(f"   ❌ Error HTTP {e.response.status_code}: {e}")
        return None
    except Exception as e:
        print(f"   ❌ Error inesperado al descargar: {type(e).__name__}: {e}")
        return None

# =========================================================================
# PASO 3: FUNCIÓN DE EXTRACCIÓN DE CORREOS
# =========================================================================

def extraer_correos_de_pdf(pdf_url):
    """
    Descarga un PDF desde una URL y extrae direcciones de correo electrónico.
    
    Esta función primero descarga el PDF desde la URL proporcionada y luego
    extrae todo el texto de cada página, buscando patrones que coincidan con
    el formato de correos electrónicos utilizando expresiones regulares.
    
    Parámetros:
    -----------
    pdf_url : str
        URL completa del archivo PDF a procesar
    
    Retorna:
    --------
    list[str] or None
        Lista de correos electrónicos únicos encontrados.
        Retorna None si no se encontraron correos o si hubo un error.
    
    Proceso:
    --------
    1. Descarga el PDF desde la URL
    2. Abre el PDF en memoria usando PyMuPDF
    3. Extrae texto de todas las páginas
    4. Aplica expresión regular para encontrar correos
    5. Elimina duplicados y retorna lista
    
    Expresión Regular Utilizada:
    ----------------------------
    [A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}
    
    Desglose:
    - [A-Za-z0-9._%+-]+  → Parte local del correo (antes del @)
    - @                  → Símbolo arroba obligatorio
    - [A-Za-z0-9.-]+     → Nombre del dominio
    - \.                 → Punto literal (escape necesario)
    - [A-Za-z]{2,}       → Extensión del dominio (mínimo 2 caracteres)
    
    Ejemplos de correos válidos que captura:
    - usuario@universidad.edu
    - nombre.apellido@instituto.org.mx
    - investigador+trabajo@centro-investigacion.es
    """
    try:
        # Paso 1: Descargar el PDF desde la URL
        pdf_bytes = descargar_pdf_desde_url(pdf_url)
        
        # Si la descarga falló, retornar None
        if pdf_bytes is None:
            return None
        
        # Paso 2: Abrir el PDF desde memoria (sin guardarlo en disco)
        texto = ""
        with fitz.open(stream=pdf_bytes, filetype="pdf") as pdf:
            # Paso 3: Iterar sobre cada página del documento
            for pagina in pdf:
                # Extraer texto plano de la página actual
                texto += pagina.get_text("text")

        # Paso 4: Aplicar expresión regular para encontrar todos los correos
        correos = re.findall(r"[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}", texto)
        
        # Paso 5: Convertir a conjunto y luego a lista para eliminar duplicados
        correos = list(set(correos))
        
        # Retornar lista de correos si hay resultados, de lo contrario None
        return correos if correos else None

    except fitz.FileDataError:
        # El archivo descargado no es un PDF válido o está corrupto
        print(f"   ⚠️ Advertencia: El archivo no es un PDF válido o está corrupto")
        return None
    except Exception as e:
        # Capturar cualquier otro error inesperado
        print(f"   ❌ Error inesperado al procesar: {type(e).__name__}: {e}")
        return None

# =========================================================================
# PASO 4: PROCESAMIENTO ITERATIVO DE TODAS LAS URLs
# =========================================================================

# Lista para almacenar resultados estructurados (diccionarios)
resultados = []

# Contador para mostrar progreso al usuario
contador = 0

print("Iniciando extracción de correos...\n")

# Iterar sobre cada URL de PDF en el DataFrame
for pdf_url in df["pdf"]:
    contador += 1
    print(f"📄 Procesando ({contador}/{len(df)}): {pdf_url}")

    # Pequeña pausa para no saturar los servidores (buena práctica)
    time.sleep(1)

    # Extraer correos del PDF en la URL actual
    correos = extraer_correos_de_pdf(pdf_url)
    
    # Guardar resultado: si hay correos, unirlos con comas; si no, guardar None
    if correos:
        print(f"   ✅ Encontrados {len(correos)} correo(s)")
        resultados.append({
            "pdf_url": pdf_url,
            "correos": ", ".join(correos),
            "cantidad": len(correos)
        })
    else:
        print(f"   ℹ️ No se encontraron correos")
        resultados.append({
            "pdf_url": pdf_url,
            "correos": None,
            "cantidad": 0
        })

# =========================================================================
# PASO 5: EXPORTACIÓN DE RESULTADOS A EXCEL
# =========================================================================

print("\n" + "="*60)
print("Generando archivo de resultados...")

# Convertir lista de diccionarios a DataFrame para facilitar exportación
df_resultados = pd.DataFrame(resultados)

# Nombre del archivo de salida
SALIDA = "RESULTADOS_CORREOS.xlsx"

# Guardar DataFrame en archivo Excel sin incluir índices
df_resultados.to_excel(SALIDA, index=False)

# =========================================================================
# ESTADÍSTICAS FINALES
# =========================================================================

total_pdfs = len(df_resultados)
pdfs_con_correos = len(df_resultados[df_resultados["cantidad"] > 0])
total_correos = df_resultados["cantidad"].sum()

print("="*60)
print("📊 RESUMEN DE EXTRACCIÓN")
print("="*60)
print(f"Total de PDFs procesados:     {total_pdfs}")
print(f"PDFs con correos encontrados: {pdfs_con_correos}")
print(f"PDFs sin correos:             {total_pdfs - pdfs_con_correos}")
print(f"Total de correos extraídos:   {total_correos}")
print(f"Promedio por PDF con correos: {total_correos/pdfs_con_correos if pdfs_con_correos > 0 else 0:.1f}")
print("="*60)
print(f"\n✅ Proceso completado. Resultados guardados en: {SALIDA}")