"""
Proyecto 5 - Interfaz web (Streamlit). Reutiliza las funciones de proyecto_pozos.py.
Ejecutar local:  streamlit run app.py
"""
import hashlib
import io
import json
import os
import random
import re
import time
from collections import Counter

import pandas as pd
import streamlit as st

import proyecto_pozos as pp  # mismas funciones: cargar, algoritmos, búsquedas, constantes

ARCHIVO_DEFECTO = "Pozos_Riego_30000.xlsx" if os.path.exists("Pozos_Riego_30000.xlsx") else "Pozos_Riego_15000.xlsx"
CONTADOR = "contador_web.json"                    # Método Alfa general (ordenación)
CONTADOR_BUSQUEDA = "contador_busqueda_web.json"  # Frecuencia general (búsqueda)
PERFILES = "perfiles_web.json"                    # Perfiles de usuario y sus conteos individuales
PATRON_ALIAS = re.compile(r"(?=.*\w)[\w .\-]{2,30}")

SECCIONES = [
    "1 · Datos",
    "2 · Ordenación",
    "3 · Búsqueda",
    "4 · Análisis comparativo",
    "5 · Método Alfa",
    "6 · Bibliografía",
]

st.set_page_config(
    page_title="Pozos de Riego · Proyecto 5",
    page_icon="💧",
    layout="wide",
    initial_sidebar_state="expanded",
)

# ───────────── Estilo institucional (sin nombres de dependencias) ─────────────
st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=Montserrat:wght@500;600;700&family=Noto+Sans:wght@400;600;700&display=swap');

html, body, [class*="css"] {
    font-family: 'Noto Sans', sans-serif;
    color: #333333;
}
h1, h2, h3, .inst-titulo, .seccion {
    font-family: 'Montserrat', sans-serif !important;
}
footer {visibility: hidden;}
.block-container {padding-top: 1.5rem; max-width: 1280px;}

/* Barra lateral */
section[data-testid="stSidebar"] {
    background-color: #F7F5F2;
    border-right: 2px solid #E2DCD2;
}

/* Franja superior institucional */
.top-strip {
    background-color: #611232;
    color: #FFFFFF;
    padding: 0.55rem 1.4rem;
    font-family: 'Montserrat', sans-serif;
    font-size: 0.85rem;
    font-weight: 600;
    letter-spacing: 0.4px;
    border-bottom: 3px solid #A57F2C;
    border-radius: 4px 4px 0 0;
    display: flex;
    align-items: center;
    gap: 10px;
}

/* Encabezado principal */
.banner {
    background-color: #F8F8F8;
    border: 1px solid #E0E0E0;
    border-top: none;
    padding: 1.2rem 1.6rem;
    border-radius: 0 0 4px 4px;
    margin-bottom: 1rem;
    display: flex;
    align-items: center;
    justify-content: space-between;
    gap: 1rem;
}
.banner h1 {
    color: #222222 !important;
    font-size: 1.65rem !important;
    font-weight: 700 !important;
    margin: 0 !important;
    padding: 0 !important;
}
.pleca-dorada {
    width: 56px;
    height: 4px;
    background-color: #A57F2C;
    margin: 0.5rem 0 0.55rem 0;
}
.banner p {
    color: #545454 !important;
    margin: 0 !important;
    font-size: 0.94rem;
}

/* Encabezado y pie de página de acceso */
.login-header {
    background-color: #611232;
    border-bottom: 4px solid #A57F2C;
    padding: 1.35rem 1.8rem;
    border-radius: 4px;
    text-align: center;
    margin-bottom: 1.5rem;
}
.login-header h2 {
    color: #FFFFFF !important;
    margin: 0.35rem 0 0 0 !important;
    font-size: 1.55rem !important;
    font-weight: 700 !important;
}
.login-sub {
    color: #F3E5AB;
    font-size: 0.95rem;
    font-weight: 500;
    margin-top: 0.3rem;
}
.inst-footer {
    background-color: #3B0B1E;
    color: #F2F2F2;
    border-top: 4px solid #A57F2C;
    text-align: center;
    padding: 1rem 1.2rem;
    border-radius: 4px;
    margin-top: 2.2rem;
    font-size: 0.86rem;
}

/* Títulos de sección con acento dorado */
.seccion {
    color: #222222;
    font-size: 1.28rem;
    font-weight: 700;
    margin: 0.4rem 0 0.2rem 0;
}
.seccion-linea {
    width: 44px;
    height: 3.5px;
    background-color: #A57F2C;
    margin-bottom: 1rem;
}

/* Tarjetas de métricas */
div[data-testid="stMetric"] {
    background-color: #FAFAFA;
    border: 1px solid #DCDCDC;
    border-left: 4px solid #611232;
    border-radius: 4px;
    padding: 0.65rem 0.95rem;
}

/* Botones estilo portal institucional */
div.stButton > button[kind="primary"],
div[data-testid="stFormSubmitButton"] > button[kind="primary"] {
    background-color: #611232 !important;
    border: 1px solid #611232 !important;
    color: #FFFFFF !important;
    border-radius: 4px !important;
    font-family: 'Montserrat', sans-serif !important;
    font-weight: 600 !important;
}
div.stButton > button[kind="primary"]:hover,
div[data-testid="stFormSubmitButton"] > button[kind="primary"]:hover {
    background-color: #9B2247 !important;
    border-color: #9B2247 !important;
}
div.stButton > button[kind="secondary"],
div[data-testid="stFormSubmitButton"] > button[kind="secondary"] {
    background-color: #FFFFFF !important;
    border: 1.5px solid #611232 !important;
    color: #611232 !important;
    border-radius: 4px !important;
    font-family: 'Montserrat', sans-serif !important;
    font-weight: 600 !important;
}
div.stButton > button[kind="secondary"]:hover,
div[data-testid="stFormSubmitButton"] > button[kind="secondary"]:hover {
    background-color: #FDF2F5 !important;
}
</style>
""", unsafe_allow_html=True)

# ───────────── Ilustraciones vectoriales temáticas ─────────────
SVG_EMBLEMA_MINI = (
    '<svg width="24" height="24" viewBox="0 0 36 36" fill="none" xmlns="http://www.w3.org/2000/svg">'
    '<circle cx="18" cy="18" r="16.5" stroke="#A57F2C" stroke-width="2" fill="#4A0D26"/>'
    '<path d="M18 7C18 7 11.5 14.5 11.5 19.2C11.5 22.8 14.4 25.7 18 25.7C21.6 25.7 24.5 22.8 24.5 19.2C24.5 14.5 18 7 18 7Z" fill="#A57F2C"/>'
    '<path d="M9 28.5C12 27 15 27 18 28.5C21 30 24 30 27 28.5" stroke="#FFFFFF" stroke-width="1.8" stroke-linecap="round"/>'
    '</svg>'
)

SVG_BANNER_DER = (
    '<svg width="118" height="68" viewBox="0 0 140 80" fill="none" xmlns="http://www.w3.org/2000/svg">'
    '<rect x="4" y="8" width="132" height="64" rx="6" fill="#FFFFFF" stroke="#DFDFDF" stroke-width="1.5"/>'
    '<path d="M36 18C36 18 25 31 25 38.5C25 44.6 29.9 49.5 36 49.5C42.1 49.5 47 44.6 47 38.5C47 31 36 18 36 18Z" fill="#1E5B4F"/>'
    '<path d="M32 38C32 41 34 43.5 37 44" stroke="#A57F2C" stroke-width="2" stroke-linecap="round"/>'
    '<path d="M18 57C24 54 30 54 36 57C42 60 48 60 54 57" stroke="#1E5B4F" stroke-width="2" stroke-linecap="round"/>'
    '<rect x="66" y="42" width="10" height="18" rx="2" fill="#A57F2C"/>'
    '<rect x="81" y="33" width="10" height="27" rx="2" fill="#9B2247"/>'
    '<rect x="96" y="24" width="10" height="36" rx="2" fill="#611232"/>'
    '<rect x="111" y="17" width="10" height="43" rx="2" fill="#1E5B4F"/>'
    '</svg>'
)

SVG_LOGIN = (
    '<div style="display:flex; justify-content:center; margin:0.2rem 0 0.5rem 0;">'
    '<svg width="170" height="92" viewBox="0 0 200 108" fill="none" xmlns="http://www.w3.org/2000/svg">'
    '<rect x="14" y="12" width="172" height="84" rx="10" fill="#FAF6F0" stroke="#E2D6C1" stroke-width="1.5"/>'
    '<circle cx="64" cy="52" r="26" fill="#611232"/>'
    '<path d="M64 33C64 33 52 47 52 55C52 61.6 57.4 67 64 67C70.6 67 76 61.6 76 55C76 47 64 33 64 33Z" fill="#A57F2C"/>'
    '<path d="M47 73C52.5 70.5 58 70.5 64 73C70 75.5 75.5 75.5 81 73" stroke="#FFFFFF" stroke-width="2" stroke-linecap="round"/>'
    '<rect x="104" y="30" width="66" height="10" rx="3" fill="#611232"/>'
    '<rect x="104" y="46" width="52" height="8" rx="3" fill="#A57F2C"/>'
    '<rect x="104" y="60" width="60" height="8" rx="3" fill="#1E5B4F"/>'
    '<circle cx="164" cy="72" r="11" fill="#FFFFFF" stroke="#611232" stroke-width="2.5"/>'
    '<line x1="172" y1="80" x2="180" y2="88" stroke="#611232" stroke-width="3" stroke-linecap="round"/>'
    '</svg></div>'
)

SVG_POZOS_DATOS = (
    '<div style="background:#FAF8F5; border:1px solid #E2DCD2; border-left:4px solid #1E5B4F; '
    'border-radius:6px; padding:0.9rem; text-align:center;">'
    '<svg width="100%" height="190" viewBox="0 0 340 190" fill="none" xmlns="http://www.w3.org/2000/svg">'
    '<rect x="10" y="132" width="320" height="46" rx="4" fill="#E8EFEA"/>'
    '<path d="M18 152C38 146 58 158 78 152C98 146 118 158 138 152C158 146 178 158 198 152C218 146 238 158 258 152C278 146 298 158 318 152" stroke="#1E5B4F" stroke-width="2.2" stroke-linecap="round"/>'
    '<path d="M18 165C38 159 58 171 78 165C98 159 118 171 138 165C158 159 178 171 198 165C218 159 238 171 258 165C278 159 298 171 318 165" stroke="#2D7A6B" stroke-width="1.8" stroke-linecap="round"/>'
    '<line x1="10" y1="132" x2="330" y2="132" stroke="#A57F2C" stroke-width="3"/>'
    '<rect x="74" y="64" width="16" height="98" rx="2" fill="#555555"/>'
    '<rect x="64" y="114" width="36" height="18" rx="2" fill="#611232"/>'
    '<path d="M56 64L82 44L108 64H56Z" fill="#A57F2C"/>'
    '<line x1="62" y1="64" x2="62" y2="114" stroke="#611232" stroke-width="3"/>'
    '<line x1="102" y1="64" x2="102" y2="114" stroke="#611232" stroke-width="3"/>'
    '<path d="M90 78H126C131 78 134 81 134 86V96" stroke="#1E5B4F" stroke-width="4" stroke-linecap="round"/>'
    '<path d="M134 103C134 103 128 111 128 115.5C128 118.8 130.7 121.5 134 121.5C137.3 121.5 140 118.8 140 115.5C140 111 134 103 134 103Z" fill="#1E5B4F"/>'
    '<path d="M26 132C26 120 34 114 42 114C42 122 36 130 26 132Z" fill="#1E5B4F"/>'
    '<path d="M44 132C44 122 51 116 58 116C58 123 53 130 44 132Z" fill="#2D7A6B"/>'
    '<rect x="172" y="24" width="146" height="92" rx="6" fill="#FFFFFF" stroke="#D5CEC2" stroke-width="1.5"/>'
    '<rect x="172" y="24" width="146" height="18" rx="6" fill="#611232"/>'
    '<circle cx="183" cy="33" r="3" fill="#A57F2C"/>'
    '<circle cx="192" cy="33" r="3" fill="#FFFFFF"/>'
    '<rect x="184" y="52" width="44" height="7" rx="2" fill="#611232"/>'
    '<rect x="234" y="52" width="70" height="7" rx="2" fill="#D9D9D9"/>'
    '<rect x="184" y="66" width="44" height="7" rx="2" fill="#A57F2C"/>'
    '<rect x="234" y="66" width="58" height="7" rx="2" fill="#D9D9D9"/>'
    '<rect x="184" y="80" width="44" height="7" rx="2" fill="#1E5B4F"/>'
    '<rect x="234" y="80" width="66" height="7" rx="2" fill="#D9D9D9"/>'
    '<rect x="184" y="94" width="44" height="7" rx="2" fill="#9B2247"/>'
    '<rect x="234" y="94" width="50" height="7" rx="2" fill="#D9D9D9"/>'
    '</svg>'
    '<div style="font-size:0.82rem; color:#555555; margin-top:0.2rem;">'
    '<strong>Monitoreo hídrico y estructura en RAM:</strong> Base de 30,000 concesiones y archivos locales'
    '</div></div>'
)

SVG_ORDENACION = (
    '<svg width="150" height="58" viewBox="0 0 180 68" fill="none" xmlns="http://www.w3.org/2000/svg">'
    '<rect x="8" y="20" width="10" height="38" rx="2" fill="#D0C7BA"/>'
    '<rect x="22" y="38" width="10" height="20" rx="2" fill="#D0C7BA"/>'
    '<rect x="36" y="12" width="10" height="46" rx="2" fill="#D0C7BA"/>'
    '<rect x="50" y="30" width="10" height="28" rx="2" fill="#D0C7BA"/>'
    '<path d="M72 36H96M96 36L89 29M96 36L89 43" stroke="#A57F2C" stroke-width="3" stroke-linecap="round" stroke-linejoin="round"/>'
    '<rect x="108" y="42" width="10" height="16" rx="2" fill="#A57F2C"/>'
    '<rect x="122" y="33" width="10" height="25" rx="2" fill="#9B2247"/>'
    '<rect x="136" y="23" width="10" height="35" rx="2" fill="#611232"/>'
    '<rect x="150" y="12" width="10" height="46" rx="2" fill="#1E5B4F"/>'
    '</svg>'
)

SVG_BUSQUEDA = (
    '<svg width="150" height="58" viewBox="0 0 180 68" fill="none" xmlns="http://www.w3.org/2000/svg">'
    '<rect x="10" y="16" width="22" height="34" rx="3" fill="#EFECE6" stroke="#CFC7B8"/>'
    '<rect x="38" y="16" width="22" height="34" rx="3" fill="#EFECE6" stroke="#CFC7B8"/>'
    '<rect x="66" y="16" width="22" height="34" rx="3" fill="#611232"/>'
    '<rect x="94" y="16" width="22" height="34" rx="3" fill="#EFECE6" stroke="#CFC7B8"/>'
    '<rect x="122" y="16" width="22" height="34" rx="3" fill="#EFECE6" stroke="#CFC7B8"/>'
    '<circle cx="77" cy="33" r="16" stroke="#A57F2C" stroke-width="3" fill="none"/>'
    '<line x1="89" y1="45" x2="101" y2="57" stroke="#A57F2C" stroke-width="3.5" stroke-linecap="round"/>'
    '</svg>'
)

SVG_ALFA = (
    '<svg width="140" height="58" viewBox="0 0 160 68" fill="none" xmlns="http://www.w3.org/2000/svg">'
    '<rect x="24" y="34" width="32" height="24" rx="3" fill="#9B2247"/>'
    '<rect x="64" y="16" width="32" height="42" rx="3" fill="#611232"/>'
    '<rect x="104" y="40" width="32" height="18" rx="3" fill="#1E5B4F"/>'
    '<circle cx="80" cy="34" r="9" fill="#A57F2C"/>'
    '<text x="80" y="38" text-anchor="middle" fill="#FFFFFF" font-family="Montserrat, sans-serif" font-size="11" font-weight="700">1</text>'
    '</svg>'
)


def seccion(texto, svg_lado=None):
    if svg_lado:
        c_tit, c_img = st.columns([4.2, 1.2], vertical_alignment="center")
        with c_tit:
            st.markdown(f'<div class="seccion">{texto}</div><div class="seccion-linea"></div>', unsafe_allow_html=True)
        with c_img:
            st.markdown(f'<div style="text-align:right;">{svg_lado}</div>', unsafe_allow_html=True)
    else:
        st.markdown(f'<div class="seccion">{texto}</div><div class="seccion-linea"></div>', unsafe_allow_html=True)


# ───────────── Fichas teóricas de cada método (para interpretar los resultados) ─────────────
INFO = {
    "Radix Sort": dict(
        tipo="Distribución (no compara elementos)", mejor="O(d·(n+b))", prom="O(d·(n+b))", peor="O(d·(n+b))",
        espacio="O(n+b)", estable="Sí",
        idea="Ordena dígito por dígito, del menos al más significativo, con un conteo estable en cada posición.",
        nota="No compara elementos entre sí, por eso las comparaciones son 0. Los movimientos equivalen a "
             "n × (número de dígitos del mayor valor)."),
    "Counting Sort": dict(
        tipo="Distribución (no compara elementos)", mejor="O(n+k)", prom="O(n+k)", peor="O(n+k)",
        espacio="O(n+k)", estable="Sí",
        idea="Cuenta cuántas veces aparece cada valor y usa esos conteos para colocar cada registro en su posición final.",
        nota="No compara elementos entre sí, por eso las comparaciones son 0. Los movimientos suman los "
             "incrementos del arreglo de conteo y las ubicaciones finales (2 × n). Requiere memoria proporcional "
             "al valor máximo (k)."),
    "Bucket Sort": dict(
        tipo="Distribución por cubetas", mejor="O(n+k)", prom="O(n+k)", peor="O(n²)",
        espacio="O(n+k)", estable="Sí (con inserción)",
        idea="Reparte los registros en cubetas por rango de valor (escala logarítmica, porque el volumen está muy "
             "sesgado) y ordena cada cubeta por inserción.",
        nota="Las comparaciones ocurren solo dentro de cada cubeta. Si muchos registros caen en la misma cubeta, "
             "se acerca al peor caso O(n²)."),
    "Quick Sort": dict(
        tipo="Comparación (divide y vencerás)", mejor="O(n log n)", prom="O(n log n)", peor="O(n²)",
        espacio="O(log n)", estable="No",
        idea="Elige un pivote (mediana de tres), reparte los elementos a ambos lados con partición de Hoare y "
             "repite en cada lado.",
        nota="Suele ser el más rápido entre los de comparación, pero un pivote desafortunado lo lleva a O(n²)."),
    "Merge Sort": dict(
        tipo="Comparación (divide y vencerás)", mejor="O(n log n)", prom="O(n log n)", peor="O(n log n)",
        espacio="O(n)", estable="Sí",
        idea="Divide la lista a la mitad, ordena cada mitad y las mezcla en orden.",
        nota="Tiempo predecible en todos los casos, a cambio de memoria adicional para las mezclas."),
    "Heap Sort": dict(
        tipo="Comparación (montículo)", mejor="O(n log n)", prom="O(n log n)", peor="O(n log n)",
        espacio="O(1)", estable="No",
        idea="Construye un montículo máximo y extrae repetidamente la raíz para colocarla al final.",
        nota="No usa memoria adicional, pero hace más comparaciones y accesos dispersos que Quick o Merge."),
}

# Métodos que se pueden comparar en el análisis extra, por campo (se excluyen combinaciones inviables en memoria)
APLICABLES_DEFECTO = {
    "id_titulo_concesion": ["Radix Sort", "Counting Sort", "Quick Sort", "Merge Sort", "Heap Sort"],
    "volumen_extraido_m3": ["Radix Sort", "Bucket Sort", "Quick Sort", "Merge Sort", "Heap Sort"],
    "fecha_concesion": ["Radix Sort", "Quick Sort", "Merge Sort", "Heap Sort"],
}

AYUDA = {
    "id_titulo_concesion": "Número entero de 6 dígitos",
    "volumen_extraido_m3": "Número entero en m³ (sin comas)",
    "fecha_concesion": "Fecha como número AAAAMMDD",
    "profundidad_pozo_m": "Número decimal exacto, con punto (ej. 120.5)",
    "caudal_litros_segundo": "Número decimal exacto, con punto (ej. 35.8)",
}
AYUDA_TEXTO = "Texto: no distingue mayúsculas ni acentos y acepta coincidencias parciales"


# ───────────── Utilidades de archivos, datos, contadores globales y perfiles ─────────────
def cargar_json(ruta, defecto):
    if os.path.exists(ruta):
        try:
            with open(ruta, encoding="utf-8") as f:
                return json.load(f)
        except Exception:
            pass
    return defecto


def guardar_json(ruta, obj):
    try:
        with open(ruta, "w", encoding="utf-8") as f:
            json.dump(obj, f, ensure_ascii=False, indent=2)
    except OSError:
        pass  # algunos hospedajes son de solo lectura; los datos siguen en memoria


def hash_clave(clave):
    return hashlib.sha256(clave.encode("utf-8")).hexdigest()


def formatear_tamano(num_bytes):
    if num_bytes < 1024:
        return f"{num_bytes:,} B"
    if num_bytes < 1024 * 1024:
        return f"{num_bytes / 1024:.2f} KB ({num_bytes:,} bytes)"
    return f"{num_bytes / (1024 * 1024):.2f} MB ({num_bytes:,} bytes)"


@st.cache_resource
def datos_predeterminados():
    t0 = time.perf_counter_ns()
    filas = pp.cargar(ARCHIVO_DEFECTO)
    t_ns = time.perf_counter_ns() - t0
    tam = os.path.getsize(ARCHIVO_DEFECTO) if os.path.exists(ARCHIVO_DEFECTO) else 0
    return filas, t_ns, tam


def parsear_archivo_local(uploaded_file):
    """Carga un archivo local (.txt o .csv) detectando codificación y separador automáticamente."""
    t0 = time.perf_counter_ns()
    nombre = uploaded_file.name
    raw = uploaded_file.getvalue()
    tam = len(raw)
    ext = os.path.splitext(nombre)[1].lower()
    tipo_origen = "Archivo local cargado (.CSV)" if ext == ".csv" else "Archivo local cargado (.TXT)"

    try:
        texto = raw.decode("utf-8-sig")
    except UnicodeDecodeError:
        texto = raw.decode("latin-1", errors="replace")

    lineas_no_vacias = [ln for ln in texto.splitlines() if ln.strip()]
    if not lineas_no_vacias:
        raise ValueError("El archivo seleccionado está vacío.")

    muestra = "\n".join(lineas_no_vacias[:10])
    # Detectar delimitador más probable
    candidatos_sep = ["\t", ";", "|", ","]
    sep = None
    for s in candidatos_sep:
        if s in muestra:
            sep = s
            break

    if sep is not None:
        df = pd.read_csv(io.StringIO(texto), sep=sep)
    else:
        # Archivo .txt de una sola columna o separado por múltiples espacios
        df = pd.read_csv(io.StringIO(texto), sep=r"\s+", engine="python")

    df = df.dropna(how="all")
    if df.empty:
        raise ValueError("No se encontraron registros válidos en el archivo.")

    campos = [str(c).strip() for c in df.columns]

    # Si coincide exactamente con las 10 columnas del proyecto, conserva esquema y reglas originales
    if campos == pp.CAMPOS:
        filas = []
        for row in df.itertuples(index=False):
            fila = []
            for col, val in zip(campos, row):
                if col in ("id_titulo_concesion", "volumen_extraido_m3", "fecha_concesion"):
                    fila.append(int(float(val)))
                elif col in ("profundidad_pozo_m", "caudal_litros_segundo"):
                    fila.append(float(val))
                else:
                    fila.append("" if pd.isna(val) else str(val).strip())
            filas.append(fila)
        t_ns = time.perf_counter_ns() - t0
        return dict(
            filas=filas,
            campos=pp.CAMPOS,
            claves=pp.CLAVES,
            metodos=pp.METODOS,
            campos_texto=pp.CAMPOS_TEXTO,
            aplicables=APLICABLES_DEFECTO,
            nombre=nombre,
            tamano=tam,
            origen=tipo_origen,
            t_carga=t_ns,
            es_estandar=True,
        )

    # Esquema dinámico para cualquier .txt o .csv personalizado
    campos_texto = set()
    filas = [[] for _ in range(len(df))]
    claves_num = []
    for col in campos:
        serie_num = pd.to_numeric(df[col], errors="coerce")
        if serie_num.notna().all() and len(df) > 0:
            es_entero = (serie_num % 1 == 0).all()
            if es_entero:
                vals = serie_num.astype(int).tolist()
                if min(vals) >= 0:
                    claves_num.append((col, "int", max(vals)))
            else:
                vals = serie_num.astype(float).tolist()
                claves_num.append((col, "float", max(vals)))
            for r_idx, v in enumerate(vals):
                filas[r_idx].append(v)
        else:
            campos_texto.add(col)
            vals = ["" if pd.isna(v) else str(v).strip() for v in df[col].tolist()]
            for r_idx, v in enumerate(vals):
                filas[r_idx].append(v)

    # Seleccionar hasta 3 campos clave para el sorteo de ordenación
    candidatos = [x[0] for x in claves_num] + [c for c in campos if c not in [x[0] for x in claves_num]]
    seleccion = candidatos[:3]
    claves = {i + 1: c for i, c in enumerate(seleccion)}
    metodos = {}
    aplicables = {}
    info_num = {x[0]: (x[1], x[2]) for x in claves_num}

    for i, c in claves.items():
        if c in info_num:
            tipo_n, mx_v = info_num[c]
            if tipo_n == "int" and mx_v <= 2_000_000:
                mets = ["Radix Sort", "Counting Sort", "Quick Sort", "Merge Sort", "Heap Sort"]
            elif tipo_n == "int":
                mets = ["Radix Sort", "Bucket Sort", "Quick Sort", "Merge Sort", "Heap Sort"]
            else:
                mets = ["Bucket Sort", "Quick Sort", "Merge Sort", "Heap Sort"]
        else:
            mets = ["Quick Sort", "Merge Sort", "Heap Sort"]
        metodos[i] = mets
        aplicables[c] = mets

    t_ns = time.perf_counter_ns() - t0
    return dict(
        filas=filas,
        campos=campos,
        claves=claves,
        metodos=metodos,
        campos_texto=campos_texto,
        aplicables=aplicables,
        nombre=nombre,
        tamano=tam,
        origen=tipo_origen,
        t_carga=t_ns,
        es_estandar=False,
    )


def dataset_predeterminado_dict():
    filas0, t0, tam0 = datos_predeterminados()
    return dict(
        filas=filas0,
        campos=pp.CAMPOS,
        claves=pp.CLAVES,
        metodos=pp.METODOS,
        campos_texto=pp.CAMPOS_TEXTO,
        aplicables=APLICABLES_DEFECTO,
        nombre=ARCHIVO_DEFECTO,
        tamano=tam0,
        origen="Base de datos predeterminada (Excel · REPDA / CONAGUA)",
        t_carga=t0,
        es_estandar=True,
    )


def obtener_dataset_activo():
    if "dataset" not in st.session_state:
        st.session_state.dataset = dataset_predeterminado_dict()
    return st.session_state.dataset


def convertir_valor_dinamico(texto, campo, campos_texto, filas, idx):
    if campo in campos_texto:
        return texto.strip()
    ejemplo = filas[0][idx] if filas else 0
    if isinstance(ejemplo, int):
        return int(texto)
    return float(texto)


@st.cache_resource
def contador_global():
    """Método Alfa general: acumulado de TODAS las ordenaciones mientras el servidor siga encendido."""
    crudo = cargar_json(CONTADOR, {})
    return Counter({m: n for m, n in crudo.items() if m in pp.ALGORITMOS and isinstance(n, int)}) \
        if isinstance(crudo, dict) else Counter()


@st.cache_resource
def contador_busqueda_global():
    """Frecuencia general de métodos de búsqueda sorteados (Lineal vs. Binaria)."""
    crudo = cargar_json(CONTADOR_BUSQUEDA, {})
    return Counter({m: n for m, n in crudo.items() if m in ("Lineal", "Binaria") and isinstance(n, int)}) \
        if isinstance(crudo, dict) else Counter()


@st.cache_resource
def perfiles_global():
    """Perfiles: {clave: {"nombre": alias, "clave_hash": str|None, "conteo": {...}, "conteo_busqueda": {...}}}."""
    crudo, ok = cargar_json(PERFILES, {}), {}
    if isinstance(crudo, dict):
        for k, v in crudo.items():
            if isinstance(v, dict) and isinstance(v.get("nombre"), str) and isinstance(v.get("conteo"), dict):
                ch = v.get("clave_hash")
                cb_raw = v.get("conteo_busqueda", {})
                ok[k] = {
                    "nombre": v["nombre"][:30],
                    "clave_hash": ch if isinstance(ch, str) else None,
                    "conteo": {m: n for m, n in v["conteo"].items()
                               if m in pp.ALGORITMOS and isinstance(n, int)},
                    "conteo_busqueda": {m: n for m, n in cb_raw.items()
                                        if m in ("Lineal", "Binaria") and isinstance(n, int)}
                    if isinstance(cb_raw, dict) else {},
                }
    return ok


def limpiar_estado_sesion():
    """Limpia por completo las ejecuciones previas, resultados, archivos cargados y navegación de la sesión."""
    claves_borrar = [
        "orden", "n_ejec", "registro", "stats",
        "tipo_busqueda", "n_busq", "resultado",
        "n_ejec_busq", "registro_busqueda", "stats_busqueda",
        "comparacion", "dataset", "ultimo_upload",
        "sb_seccion_desplegable", "menu_usuario_opcion",
        "num_preview_datos", "num_preview_menu", "num_ord_preview",
        "preset_preview_datos", "campo_cmp", "uploader_datos_local",
    ]
    for clave in claves_borrar:
        st.session_state.pop(clave, None)
    st.session_state["seccion_activa"] = SECCIONES[0]
    st.session_state["n_preview"] = 30
    st.session_state["n_ord_preview"] = 30


def autenticar_usuario(alias, clave_txt, usar_clave=True):
    """Gestiona el acceso desde la pantalla principal (con clave, sin clave o invitado)."""
    alias = " ".join(alias.split())
    clave_txt = clave_txt.strip()

    if not usar_clave and not alias:
        limpiar_estado_sesion()
        st.session_state.perfil = None
        st.session_state.usuario_nombre = "Invitado"
        st.session_state.autenticado = True
        return True, "Sesión iniciada sin clave (modo invitado)."

    if not PATRON_ALIAS.fullmatch(alias):
        return False, "El nombre de usuario debe tener de 2 a 30 caracteres (letras, números, espacios, punto o guion)."

    clave = alias.casefold()
    perfiles = perfiles_global()
    if clave in perfiles:
        reg = perfiles[clave]
        reg.setdefault("conteo_busqueda", {})
        if reg.get("clave_hash"):
            if not usar_clave or not clave_txt:
                return False, f"El usuario `{reg['nombre']}` requiere su clave para ingresar."
            if hash_clave(clave_txt) != reg["clave_hash"]:
                return False, "Clave incorrecta para este usuario."
        limpiar_estado_sesion()
        st.session_state.perfil = clave
        st.session_state.usuario_nombre = reg["nombre"]
        st.session_state.autenticado = True
        return True, f"Bienvenido de nuevo, `{reg['nombre']}`."

    limpiar_estado_sesion()
    perfiles[clave] = {
        "nombre": alias,
        "clave_hash": hash_clave(clave_txt) if (usar_clave and clave_txt) else None,
        "conteo": {},
        "conteo_busqueda": {},
    }
    guardar_json(PERFILES, perfiles)
    st.session_state.perfil = clave
    st.session_state.usuario_nombre = alias
    st.session_state.autenticado = True
    return True, f"Usuario `{alias}` registrado."


def cerrar_sesion():
    limpiar_estado_sesion()
    st.session_state.autenticado = False
    st.session_state.perfil = None
    st.session_state.usuario_nombre = None


def a_df(filas, campos):
    return pd.DataFrame(filas, columns=campos)


def ejecutar_sorteo(ds):
    """Disparador aleatorio de ORDENACIÓN (campo clave + método). La búsqueda se sortea aparte."""
    filas = ds["filas"]
    claves = ds["claves"]
    metodos = ds["metodos"]
    campos = ds["campos"]

    k_sel = random.choice(list(claves.keys()))
    campo = claves[k_sel]
    metodo = random.choice(metodos[k_sel])
    idx = campos.index(campo)
    ct = pp.Cont()
    t0 = time.perf_counter_ns()
    ordenado = pp.ALGORITMOS[metodo](filas, idx, ct)
    t = time.perf_counter_ns() - t0

    ss = st.session_state
    ss.n_ejec = ss.get("n_ejec", 0) + 1
    ss.orden = dict(
        k=k_sel, campo=campo, metodo=metodo, idx=idx, t=t, c=ct.c, m=ct.m,
        datos=ordenado, campos=campos
    )
    ss.resultado = None
    ss.setdefault("registro", []).append(
        {"Ejecución #": ss.n_ejec, "Campo Clave Seleccionado (1-3)": k_sel, "Nombre del Campo": campo,
         "Método de Ordenamiento Asignado": metodo, "Tiempo de Ejecución (ns)": t})
    ss.setdefault("stats", []).append({"Método": metodo, "t": t, "c": ct.c, "m": ct.m})

    cg = contador_global()
    cg[metodo] += 1
    guardar_json(CONTADOR, dict(cg))
    perfiles = perfiles_global()
    p = perfiles.get(ss.get("perfil"))
    if p is not None:
        p["conteo"][metodo] = p["conteo"].get(metodo, 0) + 1
        guardar_json(PERFILES, perfiles)


def sortear_busqueda():
    """Disparador aleatorio de BÚSQUEDA, independiente del de ordenación, con conteo acumulado."""
    ss = st.session_state
    ss.n_busq = ss.get("n_busq", 0) + 1
    elegido = random.choice(["Lineal", "Binaria"])
    ss.tipo_busqueda = elegido
    ss.resultado = None

    cb = contador_busqueda_global()
    cb[elegido] += 1
    guardar_json(CONTADOR_BUSQUEDA, dict(cb))

    perfiles = perfiles_global()
    p = perfiles.get(ss.get("perfil"))
    if p is not None:
        cb_p = p.setdefault("conteo_busqueda", {})
        cb_p[elegido] = cb_p.get(elegido, 0) + 1
        guardar_json(PERFILES, perfiles)


def alfa_de(conteo):
    top = max(conteo.values())
    return [m for m, n in conteo.items() if n == top], top


def mostrar_alfa(titulo, conteo, etiqueta_col="Método", color_barra="#611232"):
    conteo = {m: n for m, n in conteo.items() if n > 0}
    if not conteo:
        st.write("Aún no hay registros acumulados.")
        return
    alfas, top = alfa_de(conteo)
    st.success(f"{titulo}: **{', '.join(alfas)}** ({top} selección/es" + (", empate)" if len(alfas) > 1 else ")"))
    df = pd.DataFrame({etiqueta_col: list(conteo), "Selecciones": list(conteo.values())}).sort_values(
        "Selecciones", ascending=False)
    st.dataframe(df, hide_index=True, use_container_width=True)
    st.bar_chart(df.set_index(etiqueta_col), color=color_barra)


ss = st.session_state
ss.setdefault("autenticado", False)
ss.setdefault("n_preview", 30)
ss.setdefault("n_ord_preview", 30)
ss.setdefault("seccion_activa", SECCIONES[0])


def _sync_preview_datos():
    ss.n_preview = int(ss.num_preview_datos)


def _sync_preset_datos():
    val = ss.preset_preview_datos
    if isinstance(val, int):
        ss.n_preview = val
        ss.num_preview_datos = val


def _sync_preview_menu():
    ss.n_preview = int(ss.num_preview_menu)


def _sync_ord_preview():
    ss.n_ord_preview = int(ss.num_ord_preview)


def _sync_seccion():
    ss.seccion_activa = ss.sb_seccion_desplegable


# ───────────── Pantalla Principal: Registro de Usuario ─────────────
if not ss.autenticado:
    st.markdown(
        f'<div class="login-header">'
        f'{SVG_EMBLEMA_MINI}'
        f'<h2>Métodos de Ordenamiento y Búsqueda</h2>'
        f'<div class="login-sub">Proyecto 5 · Distribución y monitoreo de pozos de riego agrícola</div>'
        f'</div>',
        unsafe_allow_html=True,
    )

    _, col_centro, _ = st.columns([1, 1.35, 1])
    with col_centro:
        with st.container(border=True):
            st.markdown(SVG_LOGIN, unsafe_allow_html=True)
            st.markdown("<h3 style='text-align:center; color:#222222; margin-bottom:0.2rem;'>Registro de Usuario</h3>",
                        unsafe_allow_html=True)
            st.markdown("<div class='pleca-dorada' style='margin:0.4rem auto 0.8rem auto;'></div>",
                        unsafe_allow_html=True)
            st.markdown(
                "<p style='text-align:center; color:#555555; font-size:0.92rem;'>"
                "Ingresa tus datos para comenzar a explorar los métodos de ordenamiento y búsqueda.</p>",
                unsafe_allow_html=True,
            )
            with st.form("form_registro_principal"):
                usuario_in = st.text_input("Nombre de usuario", max_chars=30, placeholder="ej. Equipo 6 / Leonardo")
                clave_in = st.text_input("Clave (opcional)", type="password", max_chars=40,
                                         placeholder="Opcional: protege tu historial y Método Alfa")
                b1, b2 = st.columns(2)
                entrar_btn = b1.form_submit_button("Ingresar", type="primary", use_container_width=True)
                sin_clave_btn = b2.form_submit_button("Ingresar sin clave", use_container_width=True)

            if entrar_btn:
                ok, msg = autenticar_usuario(usuario_in, clave_in, usar_clave=True)
                if ok:
                    st.rerun()
                else:
                    st.error(msg)
            elif sin_clave_btn:
                ok, msg = autenticar_usuario(usuario_in, "", usar_clave=False)
                if ok:
                    st.rerun()
                else:
                    st.error(msg)

            st.caption("Si ingresas con un nombre de usuario, tu Método Alfa individual se guardará por separado "
                       "del general. Si pulsas «Ingresar sin clave» dejando el nombre vacío, entrarás como Invitado.")

    st.markdown(
        '<div class="inst-footer">'
        '<strong>Equipo 6:</strong> Leonardo Mendoza Santana y Ricardo &nbsp;|&nbsp; '
        '<strong>IA utilizada:</strong> Claude (Anthropic)'
        '</div>',
        unsafe_allow_html=True,
    )
    st.stop()

# ───────────── Menú Lateral Desplegable (Secciones) ─────────────
activo = perfiles_global().get(ss.get("perfil"))
nombre_usuario = activo["nombre"] if activo else (ss.get("usuario_nombre") or "Invitado")
ds = obtener_dataset_activo()

with st.sidebar:
    st.markdown(
        f'<div style="background:#611232; color:#FFFFFF; padding:0.75rem 0.9rem; border-radius:4px; '
        f'border-bottom:3px solid #A57F2C; margin-bottom:0.9rem; display:flex; align-items:center; gap:8px;">'
        f'{SVG_EMBLEMA_MINI}'
        f'<div><div style="font-family:Montserrat,sans-serif; font-weight:700; font-size:0.9rem;">PROYECTO 5</div>'
        f'<div style="font-size:0.75rem; color:#F3E5AB;">Menú de secciones</div></div></div>',
        unsafe_allow_html=True,
    )
    vista = st.selectbox(
        "Seleccionar sección",
        SECCIONES,
        index=SECCIONES.index(ss.seccion_activa),
        key="sb_seccion_desplegable",
        on_change=_sync_seccion,
    )
    st.divider()
    st.caption(f"Usuario activo: **{nombre_usuario}**")
    st.caption(f"Archivo activo: **{ds['nombre']}** ({len(ds['filas']):,} registros)")

# ───────────── Encabezado y Menú de Usuario ─────────────
st.markdown(
    f'<div class="top-strip">{SVG_EMBLEMA_MINI}<span>MÉTODOS DE ORDENAMIENTO Y BÚSQUEDA · PROYECTO 5</span></div>',
    unsafe_allow_html=True,
)

col_banner, col_user = st.columns([4.6, 1.4], vertical_alignment="center")
with col_banner:
    st.markdown(
        f'<div class="banner" style="margin-bottom:0;">'
        f'<div>'
        f'<h1>Distribución y monitoreo de pozos de riego agrícola</h1>'
        f'<div class="pleca-dorada"></div>'
        f'<p>Análisis comparativo en memoria RAM · Sector primario: gestión del agua</p>'
        f'</div>'
        f'<div>{SVG_BANNER_DER}</div>'
        f'</div>', unsafe_allow_html=True)

with col_user:
    menu_contenedor = st.popover(f"👤 {nombre_usuario}", use_container_width=True)         if hasattr(st, "popover") else st.expander(f"👤 {nombre_usuario}")
    with menu_contenedor:
        opcion_menu = st.radio(
            "Menú de usuario",
            ["Perfil", "Configuración", "? Ayuda"],
            label_visibility="collapsed",
            key="menu_usuario_opcion",
        )
        st.divider()

        if opcion_menu == "Perfil":
            st.markdown(f"**Usuario:** `{nombre_usuario}`")
            if activo:
                estado_clave = "Protegido con clave" if activo.get("clave_hash") else "Sin clave"
                cont_ind = {m: n for m, n in activo["conteo"].items() if n > 0}
                alfa_ind = ", ".join(alfa_de(cont_ind)[0]) if cont_ind else "Sin registros aún"
                st.caption(f"Estado: {estado_clave}")
                st.write(f"Ordenaciones propias: **{sum(cont_ind.values())}**")
                st.write(f"Método Alfa individual: **{alfa_ind}**")
                if st.button("Reiniciar Alfa del usuario", key="btn_reset_alfa_user", use_container_width=True):
                    activo["conteo"] = {}
                    activo["conteo_busqueda"] = {}
                    guardar_json(PERFILES, perfiles_global())
                    st.success("Conteo individual reiniciado (no afecta al general).")
                    st.rerun()
            else:
                st.caption("Modo invitado: las ejecuciones solo suman al conteo general.")
                nuevo_alias = st.text_input("Activar perfil con nombre:", max_chars=30, key="alias_desde_menu")
                if st.button("Crear / activar perfil", key="btn_activar_menu", use_container_width=True):
                    ok, msg = autenticar_usuario(nuevo_alias, "", usar_clave=False)
                    if ok:
                        st.rerun()
                    else:
                        st.error(msg)

        elif opcion_menu == "Configuración":
            st.number_input(
                "Registros en vista previa (inicio/fin)",
                min_value=1, max_value=max(1, len(ds["filas"])),
                value=min(ss.n_preview, max(1, len(ds["filas"]))), step=5,
                key="num_preview_menu", on_change=_sync_preview_menu
            )
            if activo:
                nueva_clave = st.text_input("Nueva clave (vacío para quitar)", type="password",
                                            max_chars=40, key="cfg_nueva_clave")
                if st.button("Guardar clave", key="btn_guardar_clave", use_container_width=True):
                    activo["clave_hash"] = hash_clave(nueva_clave.strip()) if nueva_clave.strip() else None
                    guardar_json(PERFILES, perfiles_global())
                    st.success("Clave actualizada.")
            else:
                st.caption("Inicia con un nombre de usuario para configurar clave de perfil.")

        elif opcion_menu == "? Ayuda":
            st.markdown(
                "**Guía rápida:**\n"
                "- **1 · Datos:** Carga la base de 30,000 títulos o un archivo local `.txt`/`.csv` en RAM.\n"
                "- **2 · Ordenación:** Sortea campo clave (1–3) y algoritmo.\n"
                "- **3 · Búsqueda:** Sortea búsqueda Lineal o Binaria (requiere ordenación previa).\n"
                "- **5 · Método Alfa:** Consulta los algoritmos más seleccionados de ordenación y búsqueda."
            )

        st.divider()
        if st.button("SALIR", type="primary", use_container_width=True, key="btn_salir_usuario"):
            cerrar_sesion()
            st.rerun()

st.write("")

# ───────────────────────────── 1 · Datos ─────────────────────────────
if vista == "1 · Datos":
    seccion("Presentación del proyecto y carga de datos")
    with st.expander("Introducción del proyecto", expanded=True):
        col_intro_txt, col_intro_img = st.columns([1.45, 1], vertical_alignment="center")
        with col_intro_txt:
            st.markdown(
                "Esta aplicación carga **30,000 títulos de concesión** de pozos destinados al riego agrícola en "
                "memoria RAM, además de permitir cargar archivos locales en formato **`.txt` o `.csv`**. "
                "Permite **ordenarlos** con un método elegido al azar según el campo clave sorteado y realizar "
                "una **búsqueda** (lineal o binaria) también sorteada, midiendo todo en nanosegundos.\n\n"
                "La ordenación y la búsqueda se sortean por separado, y solo se ejecutan cuando el usuario lo "
                "solicita, registrando comparaciones, movimientos y el algoritmo dominante (**Método Alfa**)."
            )
        with col_intro_img:
            st.markdown(SVG_POZOS_DATOS, unsafe_allow_html=True)

    # ── Selector de archivo local (.txt / .csv) y metadatos de carga
    with st.container(border=True):
        st.subheader("Carga de archivo local y metadatos")
        col_up, col_rest = st.columns([3.4, 1.4], vertical_alignment="bottom")
        with col_up:
            archivo_subido = st.file_uploader(
                "Seleccionar y cargar el archivo local de datos (.txt / .csv)",
                type=["txt", "csv"],
                key="uploader_datos_local",
                help="Selecciona un archivo .txt o .csv desde tu equipo para cargarlo en memoria RAM.",
            )
        with col_rest:
            if st.button("Cargar base de 30,000 (Excel)", use_container_width=True, key="btn_restaurar_excel"):
                st.session_state.dataset = dataset_predeterminado_dict()
                st.session_state.pop("ultimo_upload", None)
                st.session_state.pop("orden", None)
                st.session_state.resultado = None
                st.session_state.pop("comparacion", None)
                st.rerun()

        if archivo_subido is not None and ss.get("ultimo_upload") != (archivo_subido.name, archivo_subido.size):
            try:
                ss.dataset = parsear_archivo_local(archivo_subido)
                ss.ultimo_upload = (archivo_subido.name, archivo_subido.size)
                ss.pop("orden", None)
                ss.resultado = None
                ss.pop("comparacion", None)
                ss.n_preview = min(30, len(ss.dataset["filas"]))
                ds = ss.dataset
            except Exception as exc:
                st.error(f"No se pudo procesar el archivo seleccionado: {exc}")

        m1, m2, m3, m4 = st.columns(4)
        m1.metric("Nombre del archivo", ds["nombre"])
        m2.metric("Tamaño", formatear_tamano(ds["tamano"]))
        m3.metric("Registros en RAM", f"{len(ds['filas']):,}")
        m4.metric("Tiempo de carga (ns)", f"{ds['t_carga']:,}")

        c_orig, c_remedir = st.columns([3.4, 1.4], vertical_alignment="center")
        c_orig.markdown(
            f"**Origen:** {ds['origen']} &nbsp;|&nbsp; "
            f"**Columnas detectadas:** {len(ds['campos'])}"
        )
        if c_remedir.button("Medir la carga de nuevo", key="btn_carga", use_container_width=True):
            if ds["es_estandar"] and ds["nombre"] == ARCHIVO_DEFECTO:
                t0 = time.perf_counter_ns()
                pp.cargar(ARCHIVO_DEFECTO)
                ds["t_carga"] = time.perf_counter_ns() - t0
                st.rerun()
            elif archivo_subido is not None:
                ss.dataset = parsear_archivo_local(archivo_subido)
                st.rerun()

    with st.expander("Origen de los datos: qué campos son reales y cuáles simulados"):
        if ds["es_estandar"]:
            st.markdown(
                "Los registros provienen del reporte público del REPDA (aprovechamientos de uso **agrícola** con "
                "extracción de **aguas subterráneas**). Ese reporte **no publica** municipio, profundidad, estatus ni "
                "caudal del pozo, por lo que esos cuatro campos se **simularon** para completar la estructura de 10 "
                "campos pedida en el proyecto."
            )
            st.dataframe(pd.DataFrame([
                ("id_titulo_concesion", "Real", "Folio numérico del número de título"),
                ("volumen_extraido_m3", "Real", "Volumen de extracción anual, redondeado"),
                ("fecha_concesion", "Real", "Fecha de registro del título (AAAAMMDD)"),
                ("nombre_titular", "Real", "Titular del título"),
                ("estado", "Real", "Entidad federativa tomada de la clave del título"),
                ("uso_principal", "Real", "Uso agrícola"),
                ("municipio", "Simulado", "Municipio agrícola del estado, al azar"),
                ("profundidad_pozo_m", "Simulado", "Valor aleatorio entre 15 y 450 m"),
                ("estatus_pozo", "Simulado", "Activo, Mantenimiento, Suspendido o Clausurado"),
                ("caudal_litros_segundo", "Simulado", "Estimado a partir del volumen anual (12 h/día de bombeo)"),
            ], columns=["Campo", "Origen", "Detalle"]), hide_index=True, use_container_width=True)
        else:
            roles_inv = {v: f"Campo Clave {k}" for k, v in ds["claves"].items()}
            filas_esq = [
                (c, roles_inv.get(c, "Informativo"), "Texto" if c in ds["campos_texto"] else "Numérico",
                 ds["origen"])
                for c in ds["campos"]
            ]
            st.dataframe(pd.DataFrame(filas_esq, columns=["Campo", "Rol asignado", "Tipo", "Origen"]),
                         hide_index=True, use_container_width=True)

    st.success(
        f"Se cargaron **{len(ds['filas']):,}** registros en memoria RAM desde **{ds['nombre']}** "
        f"en **{ds['t_carga']:,} nanosegundos**."
    )

    st.divider()
    # ── Control selector de cantidad de registros a visualizar
    total_regs = len(ds["filas"])
    n_actual = min(max(1, ss.n_preview), max(1, total_regs))
    ss.n_preview = n_actual

    col_sel1, col_sel2, _ = st.columns([1.4, 1.4, 2.0], vertical_alignment="bottom")
    with col_sel1:
        opciones_rapidas = [x for x in [10, 30, 50, 100, 250, 500] if x <= total_regs]
        if n_actual not in opciones_rapidas:
            opciones_rapidas = sorted(opciones_rapidas + [n_actual])
        st.selectbox(
            "Selección rápida de cantidad",
            opciones_rapidas,
            index=opciones_rapidas.index(n_actual),
            key="preset_preview_datos",
            on_change=_sync_preset_datos,
        )
    with col_sel2:
        st.number_input(
            f"Cantidad exacta a visualizar (1 a {total_regs:,})",
            min_value=1, max_value=max(1, total_regs), value=n_actual, step=5,
            key="num_preview_datos", on_change=_sync_preview_datos,
        )

    n_prev = min(ss.n_preview, total_regs)
    c1, c2 = st.columns(2)
    with c1:
        st.subheader(f"Primeros {n_prev:,} registros")
        st.dataframe(a_df(ds["filas"][:n_prev], ds["campos"]), use_container_width=True, hide_index=True)
    with c2:
        st.subheader(f"Últimos {n_prev:,} registros")
        st.dataframe(a_df(ds["filas"][-n_prev:], ds["campos"]), use_container_width=True, hide_index=True)

# ───────────────────────────── 2 · Ordenación ─────────────────────────────
elif vista == "2 · Ordenación":
    seccion("Disparador aleatorio de ordenación", SVG_ORDENACION)
    st.write(f"Al pulsar el botón se sortea el campo clave (1 a {len(ds['claves'])}) y el método de ordenamiento "
             f"que le corresponde sobre los **{len(ds['filas']):,}** registros cargados en RAM.")
    etiqueta = "Repetir ordenación aleatoria" if "orden" in ss else "Ejecutar ordenación aleatoria"
    if st.button(etiqueta, type="primary", key="btn_orden"):
        with st.spinner(f"Sorteando campo y método, y ordenando {len(ds['filas']):,} registros…"):
            ejecutar_sorteo(ds)

    if "orden" not in ss:
        st.info("Aún no se ha ejecutado ninguna ordenación.")
    else:
        o = ss.orden
        st.info(f"Campo clave sorteado: **{o['k']}** ({o['campo']}) · Método sorteado: **{o['metodo']}**")
        st.success(
            f"Se ordenaron {len(o['datos']):,} registros por el campo **{o['campo']}** usando el método "
            f"**{o['metodo']}** en **{o['t']:,}** nanosegundos. Comparaciones: **{o['c']:,}**, "
            f"Intercambios/Movimientos: **{o['m']:,}**"
        )
        m1, m2, m3 = st.columns(3)
        m1.metric("Tiempo (ns)", f"{o['t']:,}")
        m2.metric("Comparaciones", f"{o['c']:,}")
        m3.metric("Intercambios / Movimientos", f"{o['m']:,}")

        inf = INFO[o["metodo"]]
        with st.container(border=True):
            st.markdown(f"**Interpretación del resultado · {o['metodo']}** — {inf['tipo']}")
            st.markdown(f"- **Idea:** {inf['idea']}")
            st.markdown(f"- **Complejidad:** mejor {inf['mejor']} · promedio {inf['prom']} · peor {inf['peor']} · "
                        f"espacio {inf['espacio']} · estable: {inf['estable']}")
            st.markdown(f"- **En esta ejecución:** {o['t'] / len(o['datos']):,.0f} ns por registro; "
                        f"{o['c'] / len(o['datos']):,.1f} comparaciones y {o['m'] / len(o['datos']):,.1f} "
                        f"movimientos por registro.")
            st.markdown(f"- **Nota:** {inf['nota']}")

        col_cant_ord, _ = st.columns([1.4, 2.6])
        with col_cant_ord:
            st.number_input(
                "Cantidad de registros ordenados a visualizar",
                min_value=1, max_value=len(o["datos"]),
                value=min(ss.n_ord_preview, len(o["datos"])), step=5,
                key="num_ord_preview", on_change=_sync_ord_preview
            )
        n_op = min(ss.n_ord_preview, len(o["datos"]))

        f1, f2 = st.columns(2)
        f1.markdown(f"**Primeros {n_op:,} ordenados**")
        f1.dataframe(a_df(o["datos"][:n_op], o["campos"]), hide_index=True, use_container_width=True)
        f2.markdown(f"**Últimos {n_op:,} ordenados**")
        f2.dataframe(a_df(o["datos"][-n_op:], o["campos"]), hide_index=True, use_container_width=True)

        st.divider()
        seccion("Registro de ejecuciones")
        reg = pd.DataFrame(ss.registro)
        st.dataframe(reg, hide_index=True, use_container_width=True)
        st.download_button("Descargar registro (CSV)", reg.to_csv(index=False).encode("utf-8-sig"),
                           "registro_ejecuciones.csv", "text/csv")

        st.subheader("Resumen por método (esta sesión)")
        est = pd.DataFrame(ss.stats)
        resumen = est.groupby("Método").agg(
            Veces=("t", "size"), **{"Tiempo promedio (ns)": ("t", "mean"), "Tiempo mínimo (ns)": ("t", "min"),
                                    "Tiempo máximo (ns)": ("t", "max"), "Comparaciones (prom.)": ("c", "mean"),
                                    "Movimientos (prom.)": ("m", "mean")}).round(0).astype(int).reset_index()
        st.dataframe(resumen, hide_index=True, use_container_width=True)
        st.caption("Cada método se ejecuta sobre el campo que le tocó en el sorteo, así que estos tiempos no son "
                   "directamente comparables entre métodos. Para una comparación justa usa la sección 4.")

# ───────────────────────────── 3 · Búsqueda ─────────────────────────────
elif vista == "3 · Búsqueda":
    seccion("Disparador aleatorio de búsqueda", SVG_BUSQUEDA)
    st.write("El tipo de búsqueda (lineal o binaria) se sortea de forma independiente a la ordenación.")
    if st.button("Sortear tipo de búsqueda", type="primary", key="btn_busq"):
        sortear_busqueda()

    tipo = ss.get("tipo_busqueda")
    if tipo is None:
        st.info("Aún no se ha sorteado el tipo de búsqueda.")
    else:
        st.info(f"Tipo de búsqueda sorteada: **{tipo}**")
        if tipo == "Binaria" and "orden" not in ss:
            st.warning("La búsqueda binaria requiere un campo clave ordenado. Ejecuta primero la ordenación en la "
                       "sección «2 · Ordenación» y regresa aquí.")
        else:
            n_b, n_e = ss.get("n_busq", 0), ss.get("n_ejec", 0)
            if tipo == "Binaria":
                o = ss.orden
                campo_b, base, idx_b, campos_act = o["campo"], o["datos"], o["idx"], o["campos"]
                st.write(f"Se usará el campo clave de la última ordenación: **{campo_b}** (método {o['metodo']}).")
            else:
                campos_act = ds["campos"]
                campo_b = st.selectbox("Campo donde buscar (clave o informativo)", campos_act,
                                       key=f"campo_busq_{n_b}")
                base, idx_b = ds["filas"], campos_act.index(campo_b)

            es_texto = campo_b in ds["campos_texto"]
            ejemplo = str(random.Random(n_b * 1000 + n_e).choice(base)[idx_b])
            ayuda_txt = AYUDA_TEXTO if es_texto else AYUDA.get(campo_b, "Valor numérico exacto")
            st.caption("Formato esperado: " + ayuda_txt)
            with st.form(f"form_busqueda_{n_b}_{n_e}"):
                valor_txt = st.text_input(f"Dato a buscar en {campo_b}", placeholder=f"ej. {ejemplo}",
                                          key=f"valor_{n_b}_{n_e}_{campo_b}")
                enviar = st.form_submit_button("Buscar", type="primary")

            if enviar and valor_txt.strip():
                limpio = valor_txt.strip()
                if not es_texto:
                    limpio = limpio.replace(" ", "")
                    limpio = limpio.replace(",", ".") if campo_b in ("profundidad_pozo_m", "caudal_litros_segundo") \
                        else limpio.replace(",", "")
                try:
                    valor = convertir_valor_dinamico(limpio, campo_b, ds["campos_texto"], base, idx_b)
                except ValueError:
                    st.error("Valor no válido para ese campo. Revisa el formato esperado.")
                else:
                    if tipo == "Binaria":
                        fn = pp.busqueda_binaria
                    elif es_texto:
                        fn = pp.busqueda_lineal_texto
                    else:
                        fn = pp.busqueda_lineal
                    t0 = time.perf_counter_ns()
                    hallados, cts = fn(base, idx_b, valor)
                    t_b = time.perf_counter_ns() - t0
                    ss.n_ejec_busq = ss.get("n_ejec_busq", 0) + 1
                    ss.resultado = dict(tipo=tipo, campo=campo_b, valor=valor, hallados=hallados,
                                        c=cts.c, t=t_b, texto=es_texto and tipo == "Lineal", campos=campos_act)
                    ss.setdefault("registro_busqueda", []).append({
                        "Ejecución #": ss.n_ejec_busq,
                        "Método de Búsqueda": tipo,
                        "Campo Buscado": campo_b,
                        "Dato Buscado": str(valor),
                        "Coincidencias": len(hallados),
                        "Comparaciones": cts.c,
                        "Tiempo de Ejecución (ns)": t_b,
                    })
                    ss.setdefault("stats_busqueda", []).append({
                        "Método": tipo,
                        "t": t_b,
                        "c": cts.c,
                    })

            r = ss.get("resultado")
            if r:
                msg = (f"Búsqueda {r['tipo']} en {r['campo']} = {r['valor']}: **{len(r['hallados']):,}** "
                       f"coincidencia(s), **{r['c']:,}** comparaciones, **{r['t']:,}** nanosegundos.")
                if r["texto"]:
                    msg += " (Sin distinguir mayúsculas/acentos; coincidencia parcial.)"
                (st.success if r["hallados"] else st.warning)(msg)
                if r["hallados"]:
                    st.dataframe(a_df(r["hallados"][:50], r["campos"]), hide_index=True, use_container_width=True)
                    if len(r["hallados"]) > 50:
                        st.caption(f"Se muestran 50 de {len(r['hallados']):,} coincidencias.")
                else:
                    st.caption("Sin resultados: revisa el formato o prueba con un dato que exista "
                               "(el ejemplo gris del campo existe).")

    if ss.get("registro_busqueda"):
        st.divider()
        seccion("Registro de ejecuciones")
        reg_b = pd.DataFrame(ss.registro_busqueda)
        st.dataframe(reg_b, hide_index=True, use_container_width=True)
        st.download_button("Descargar registro (CSV)", reg_b.to_csv(index=False).encode("utf-8-sig"),
                           "registro_busquedas.csv", "text/csv")

        st.subheader("Resumen por método (esta sesión)")
        est_b = pd.DataFrame(ss.stats_busqueda)
        resumen_b = est_b.groupby("Método").agg(
            Veces=("t", "size"),
            **{
                "Tiempo promedio (ns)": ("t", "mean"),
                "Tiempo mínimo (ns)": ("t", "min"),
                "Tiempo máximo (ns)": ("t", "max"),
                "Comparaciones (prom.)": ("c", "mean"),
            },
        ).round(0).astype(int).reset_index()
        st.dataframe(resumen_b, hide_index=True, use_container_width=True)

# ───────────────────────────── 4 · Análisis comparativo ─────────────────────────────
elif vista == "4 · Análisis comparativo":
    seccion("Análisis comparativo (complementario)")
    st.caption(f"Ejecuta varios métodos sobre el mismo campo de **{ds['nombre']}** ({len(ds['filas']):,} registros) "
               "para compararlos en igualdad de condiciones. No modifica el registro ni el Método Alfa.")
    campo_cmp = st.selectbox("Campo a comparar", list(ds["aplicables"]), key="campo_cmp")
    if st.button("Comparar métodos", type="primary", key="btn_cmp"):
        idx_c = ds["campos"].index(campo_cmp)
        filas_cmp = []
        with st.spinner("Ejecutando métodos…"):
            for met in ds["aplicables"][campo_cmp]:
                ctc = pp.Cont()
                t0 = time.perf_counter_ns()
                res = pp.ALGORITMOS[met](ds["filas"], idx_c, ctc)
                tc = time.perf_counter_ns() - t0
                ok = all(res[i][idx_c] <= res[i + 1][idx_c] for i in range(len(res) - 1))
                filas_cmp.append({"Método": met, "Tiempo (ns)": tc, "Comparaciones": ctc.c,
                                  "Movimientos": ctc.m, "Orden correcto": "Sí" if ok else "No"})
        d = pd.DataFrame(filas_cmp).sort_values("Tiempo (ns)").reset_index(drop=True)
        d["Veces más lento que el mejor"] = (d["Tiempo (ns)"] / d["Tiempo (ns)"].min()).round(1)
        ss.comparacion = (campo_cmp, d)

    if ss.get("comparacion"):
        cc, dcmp = ss.comparacion
        st.markdown(f"**Resultado sobre `{cc}`** — el más rápido fue **{dcmp.iloc[0]['Método']}**.")
        st.dataframe(dcmp, hide_index=True, use_container_width=True)
        st.caption("Los tiempos varían un poco entre corridas por la carga del servidor; repite para confirmar "
                   "tendencias.")
    else:
        st.info("Aún no se ha ejecutado ninguna comparación.")

# ───────────────────────────── 5 · Método Alfa ─────────────────────────────
elif vista == "5 · Método Alfa":
    seccion("Método Alfa · Ordenación", SVG_ALFA)
    st.write("El Método Alfa es el método de ordenamiento más veces seleccionado por el sorteo. Se lleva por "
             "separado para tu perfil y para el conjunto de todas las ordenaciones.")
    a1, a2 = st.columns(2)
    with a1:
        st.subheader("Perfil activo")
        activo_tab = perfiles_global().get(ss.get("perfil"))
        if activo_tab:
            mostrar_alfa(f"Método Alfa de `{activo_tab['nombre']}`", activo_tab["conteo"])
        else:
            st.info("Ingresaste sin perfil activo. Puedes activar un usuario desde el menú superior derecho "
                    "para llevar tu Método Alfa individual.")
    with a2:
        st.subheader("General")
        mostrar_alfa("Método Alfa general", contador_global())
        st.caption("Incluye todas las ordenaciones de todos los visitantes. Se reinicia si el servidor se reinicia.")

    st.divider()
    seccion("Frecuencia de métodos de búsqueda")
    st.write("Conteo acumulado de las veces que el disparador aleatorio ha seleccionado **Búsqueda Lineal** o "
             "**Búsqueda Binaria**.")
    b1, b2 = st.columns(2)
    with b1:
        st.subheader("Perfil activo")
        if activo_tab:
            mostrar_alfa(
                f"Búsqueda más sorteada de `{activo_tab['nombre']}`",
                activo_tab.get("conteo_busqueda", {}),
                etiqueta_col="Tipo de búsqueda",
                color_barra="#A57F2C",
            )
        else:
            st.info("Inicia un perfil en el menú superior derecho para llevar tu conteo individual de búsqueda.")
    with b2:
        st.subheader("General")
        mostrar_alfa(
            "Búsqueda más sorteada (general)",
            contador_busqueda_global(),
            etiqueta_col="Tipo de búsqueda",
            color_barra="#1E5B4F",
        )

    perfiles = perfiles_global()
    if perfiles:
        st.divider()
        st.subheader("Perfiles registrados")
        filas_p = []
        for p in perfiles.values():
            cont = {m: n for m, n in p["conteo"].items() if n > 0}
            cont_b = {m: n for m, n in p.get("conteo_busqueda", {}).items() if n > 0}
            filas_p.append({
                "Perfil": p["nombre"],
                "Ordenaciones": sum(cont.values()),
                "Método Alfa": ", ".join(alfa_de(cont)[0]) if cont else "—",
                "Búsquedas sorteadas": sum(cont_b.values()),
                "Búsqueda frecuente": ", ".join(alfa_de(cont_b)[0]) if cont_b else "—",
            })
        st.dataframe(pd.DataFrame(filas_p).sort_values("Ordenaciones", ascending=False),
                     hide_index=True, use_container_width=True)

# ───────────────────────────── 6 · Bibliografía ─────────────────────────────
elif vista == "6 · Bibliografía":
    seccion("Bibliografía y recursos utilizados")

    st.subheader("Fuentes de datos")
    st.markdown(
        "- Comisión Nacional del Agua [CONAGUA]. (s. f.). *Registro Público de Derechos de Agua (REPDA)*. "
        "Gobierno de México. Reporte de títulos de concesión (`ReporteRepda.csv`). "
        "[https://www.gob.mx/conagua](https://www.gob.mx/conagua)\n"
        "- Gobierno de México. (s. f.). *Catálogo de Datos Abiertos del Gobierno Federal*. "
        "[https://www.datos.gob.mx/](https://www.datos.gob.mx/)"
    )
    st.caption("Los campos municipio, profundidad, estatus y caudal del pozo no provienen de estas fuentes: "
               "fueron simulados (ver «Origen de los datos» en la sección 1).")

    st.subheader("Herramientas de software")
    st.markdown(
        "- Python Software Foundation. *Python*. [https://www.python.org](https://www.python.org)\n"
        "- Streamlit Inc. *Streamlit* (interfaz web y Streamlit Community Cloud para el despliegue público). "
        "[https://docs.streamlit.io](https://docs.streamlit.io)\n"
        "- The pandas development team. *pandas* (manejo de tablas de datos). "
        "[https://pandas.pydata.org](https://pandas.pydata.org)\n"
        "- Gazoni, E. y Clark, C. *openpyxl* (lectura y escritura de archivos Excel). "
        "[https://openpyxl.readthedocs.io](https://openpyxl.readthedocs.io)\n"
        "- GitHub, Inc. *GitHub* (repositorio del código). [https://github.com](https://github.com)"
    )

    st.subheader("Uso de inteligencia artificial")
    st.markdown(
        "- Anthropic. (2026). *Claude* (modelo Claude Sonnet 5.5) [Asistente de inteligencia artificial]. "
        "[https://claude.ai](https://claude.ai)"
    )
    st.markdown(
        "Claude se utilizó como asistente de programación durante todo el proyecto para: analizar el documento de "
        "requerimientos; identificar los campos del Excel y mapearlos a las columnas del REPDA; escribir los "
        "scripts en Python que preparan los 30,000 registros; implementar los algoritmos de ordenamiento (Radix, "
        "Counting, Bucket, Quick, Merge y Heap Sort) y de búsqueda (lineal y binaria) con su medición en "
        "nanosegundos; construir la interfaz web con Streamlit, incluidos los perfiles de usuario y el rediseño "
        "visual; depurar errores; preparar el despliegue público; y proponer mejoras a partir de una "
        "retroalimentación integral del proyecto."
    )

st.markdown(
    '<div class="inst-footer">'
    'Proyecto 5 · Métodos de Ordenamiento y Búsqueda &nbsp;|&nbsp; '
    '<strong>Equipo 6:</strong> Leonardo Mendoza Santana y Ricardo &nbsp;|&nbsp; '
    '<strong>IA utilizada:</strong> Claude (Anthropic)'
    '</div>',
    unsafe_allow_html=True,
)

proyecto_pozos
 PY 

preparar_datos
"""
Proyecto 5 - Preparación de datos (REPDA -> Excel de 30,000 registros x 10 campos)

Entrada : ReporteRepda.csv (REPDA/CONAGUA, ~540,000 títulos, 14 columnas)
Salida  : Pozos_Riego_15000.xlsx  (hojas: Datos, Registro_Ejecucion, Mapeo_Campos)

Campos REALES (derivados del CSV): id_titulo_concesion, volumen_extraido_m3, fecha_concesion,
                                   nombre_titular, estado, uso_principal
Campos SIMULADOS (el REPDA no los publica): municipio, profundidad_pozo_m, estatus_pozo,
                                            caudal_litros_segundo   (semilla fija, reproducibles)
"""
import re
import sys
import numpy as np
import pandas as pd
from openpyxl import Workbook
from openpyxl.styles import Font, PatternFill, Alignment
from openpyxl.utils import get_column_letter

CSV = sys.argv[1] if len(sys.argv) > 1 else "ReporteRepda.csv"
SALIDA = sys.argv[2] if len(sys.argv) > 2 else "Pozos_Riego_30000.xlsx"
N = 30_000
SEMILLA = 2026

# Clave de 3 letras que aparece dentro del número de título -> entidad federativa
ESTADOS = {
    "AGS": "Aguascalientes", "BCA": "Baja California", "BCS": "Baja California Sur", "CAM": "Campeche",
    "CHS": "Chiapas", "CHI": "Chihuahua", "COA": "Coahuila", "COL": "Colima", "DGO": "Durango",
    "GUA": "Guanajuato", "GRO": "Guerrero", "HGO": "Hidalgo", "JAL": "Jalisco", "MEX": "Estado de México",
    "MCH": "Michoacán", "MOR": "Morelos", "NAY": "Nayarit", "NVL": "Nuevo León", "OAX": "Oaxaca",
    "PUE": "Puebla", "QRO": "Querétaro", "QNR": "Quintana Roo", "SLP": "San Luis Potosí",
    "SIN": "Sinaloa", "SON": "Sonora", "TAB": "Tabasco", "TAM": "Tamaulipas", "TLX": "Tlaxcala",
    "VER": "Veracruz", "YUC": "Yucatán", "ZAC": "Zacatecas",
}

# Municipios agrícolas representativos por estado (catálogo para el campo simulado "municipio")
MUNICIPIOS = {
    "Aguascalientes": ["Pabellón de Arteaga", "Calvillo", "Rincón de Romos", "Jesús María"],
    "Baja California": ["Mexicali", "Ensenada", "Tecate", "San Quintín"],
    "Baja California Sur": ["Comondú", "La Paz", "Mulegé", "Los Cabos"],
    "Campeche": ["Hopelchén", "Champotón", "Calkiní", "Candelaria"],
    "Chiapas": ["Villaflores", "Tapachula", "Villa Corzo", "Frontera Comalapa"],
    "Chihuahua": ["Delicias", "Cuauhtémoc", "Camargo", "Jiménez"],
    "Coahuila": ["Torreón", "Francisco I. Madero", "San Pedro", "Matamoros"],
    "Colima": ["Tecomán", "Armería", "Colima", "Coquimatlán"],
    "Durango": ["Gómez Palacio", "Lerdo", "Tlahualilo", "Santiago Papasquiaro"],
    "Guanajuato": ["Celaya", "Irapuato", "Salamanca", "Valle de Santiago"],
    "Guerrero": ["Iguala", "Tecpan de Galeana", "Coyuca de Benítez", "Cocula"],
    "Hidalgo": ["Ixmiquilpan", "Tula de Allende", "Actopan", "Francisco I. Madero"],
    "Jalisco": ["Autlán de Navarro", "Ameca", "Ojuelos de Jalisco", "Tequila"],
    "Estado de México": ["Jilotepec", "Atlacomulco", "Texcoco", "Tenancingo"],
    "Michoacán": ["Zamora", "Apatzingán", "Buenavista", "La Piedad"],
    "Morelos": ["Cuautla", "Yautepec", "Ayala", "Jojutla"],
    "Nayarit": ["Santiago Ixcuintla", "Tepic", "Ruiz", "Compostela"],
    "Nuevo León": ["Linares", "Montemorelos", "General Terán", "Galeana"],
    "Oaxaca": ["Tlacolula", "Ejutla de Crespo", "Ocotlán", "Santiago Juxtlahuaca"],
    "Puebla": ["Tehuacán", "Tecamachalco", "Atlixco", "Huejotzingo"],
    "Querétaro": ["San Juan del Río", "Pedro Escobedo", "Colón", "Querétaro"],
    "Quintana Roo": ["Othón P. Blanco", "Felipe Carrillo Puerto", "José María Morelos", "Bacalar"],
    "San Luis Potosí": ["Villa de Arista", "Matehuala", "Rioverde", "Ciudad Fernández"],
    "Sinaloa": ["Culiacán", "Guasave", "Ahome", "Navolato"],
    "Sonora": ["Hermosillo", "Cajeme", "Caborca", "Navojoa"],
    "Tabasco": ["Cárdenas", "Huimanguillo", "Balancán", "Centla"],
    "Tamaulipas": ["Río Bravo", "Reynosa", "El Mante", "Valle Hermoso"],
    "Tlaxcala": ["Calpulalpan", "Huamantla", "Tlaxco", "Cuapiaxtla"],
    "Veracruz": ["Tuxpan", "Cosamaloapan", "Pánuco", "Martínez de la Torre"],
    "Yucatán": ["Tizimín", "Tekax", "Peto", "Valladolid"],
    "Zacatecas": ["Fresnillo", "Calera", "Sombrerete", "Villa de Cos"],
}

ESTATUS = ["Activo", "Mantenimiento", "Suspendido", "Clausurado"]
P_ESTATUS = [0.80, 0.08, 0.08, 0.04]


def num(serie):
    """'579 300.00' -> 579300.0"""
    return pd.to_numeric(serie.str.replace(r"[\s,]", "", regex=True), errors="coerce")


def main():
    df = pd.read_csv(CSV, encoding="utf-8-sig", dtype=str)
    df.columns = ["titular", "titulo", "uso", "autoridad", "fecha", "vol_ext", "n_sup", "v_sup",
                  "n_sub", "v_sub", "n_desc", "v_desc", "n_zf", "sup"]
    print(f"Registros en CSV: {len(df):,}")

    # 1) Filtro: uso agrícola con aprovechamiento de aguas subterráneas (pozos)
    df = df[df["uso"].str.strip().str.upper().eq("AGRICOLA")]
    df = df[(num(df["v_sub"]) > 0) & (num(df["vol_ext"]) > 0)]

    # 2) id_titulo_concesion: folio numérico de 6 dígitos del título (04MCH162608/18AMDL26 -> 162608)
    ext = df["titulo"].str.extract(r"^[0-9A-Z_]{1,2}([A-Z]{3})(\d{6})/")
    df = df.assign(cve=ext[0], folio=ext[1])
    df = df[df["cve"].isin(ESTADOS) & df["folio"].notna()]

    # 3) Fecha válida -> entero AAAAMMDD
    f = pd.to_datetime(df["fecha"], format="%d/%m/%Y", errors="coerce")
    df = df[f.notna()]
    f = f[f.notna()]

    df = df.assign(
        id_titulo_concesion=df["folio"].astype(int),
        volumen_extraido_m3=num(df["vol_ext"]).round().astype(int),
        fecha_concesion=f.dt.strftime("%Y%m%d").astype(int),
        nombre_titular=df["titular"].fillna("").str.strip().str.replace(r"\s{2,}", " ", regex=True).str.slice(0, 80),
        estado=df["cve"].map(ESTADOS),
        uso_principal="Agrícola",
    )
    df = df[df["nombre_titular"] != ""]
    # El folio debe ser único (campo clave)
    df = df.drop_duplicates("id_titulo_concesion")
    print(f"Candidatos válidos (únicos): {len(df):,}")

    # 4) Muestra reproducible de 30,000
    rng = np.random.default_rng(SEMILLA)
    df = df.sample(N, random_state=SEMILLA).reset_index(drop=True)

    # 5) Campos simulados (no existen en el REPDA)
    df["municipio"] = [rng.choice(MUNICIPIOS[e]) for e in df["estado"]]
    df["profundidad_pozo_m"] = np.clip(rng.lognormal(np.log(110), 0.55, N), 15, 450).round(1)
    df["estatus_pozo"] = rng.choice(ESTATUS, N, p=P_ESTATUS)
    # Gasto medio estimado si el pozo operara ~12 h/día: Q = V / (365 d * 12 h * 3600 s) * 1000 L/m3
    q = df["volumen_extraido_m3"] * 1000 / (365 * 12 * 3600) * rng.normal(1.0, 0.12, N)
    df["caudal_litros_segundo"] = np.clip(q, 0.1, None).round(1)

    cols = ["id_titulo_concesion", "volumen_extraido_m3", "fecha_concesion", "nombre_titular", "estado",
            "municipio", "profundidad_pozo_m", "estatus_pozo", "caudal_litros_segundo", "uso_principal"]
    out = df[cols]
    escribir_excel(out, SALIDA)
    out.to_csv(SALIDA.replace(".xlsx", ".csv"), index=False, encoding="utf-8-sig")
    print(f"Listo: {SALIDA}")
    print(out.head(5).to_string())


def escribir_excel(d, ruta):
    wb = Workbook()
    azul = PatternFill("solid", fgColor="1F4E78")
    verde = PatternFill("solid", fgColor="E2EFDA")
    ambar = PatternFill("solid", fgColor="FFF2CC")
    blanco = Font(bold=True, color="FFFFFF")

    # --- Hoja Datos
    ws = wb.active
    ws.title = "Datos"
    ws.append(list(d.columns))
    for fila in d.itertuples(index=False):
        ws.append([x.item() if hasattr(x, "item") else x for x in fila])
    for c in ws[1]:
