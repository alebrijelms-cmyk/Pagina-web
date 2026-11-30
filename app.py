"""
Proyecto 5 - Interfaz web (Streamlit). Reutiliza las funciones de proyecto_pozos.py.
Ejecutar local:  streamlit run app.py
"""
import csv
import hashlib
import io
import json
import os
import random
import re
import threading
import time
from collections import Counter

import pandas as pd
import streamlit as st

import proyecto_pozos as pp  # mismas funciones: algoritmos, búsquedas, constantes

CONTADOR = "contador_web.json"                    # Método Alfa general (ordenación)
CONTADOR_BUSQUEDA = "contador_busqueda_web.json"  # Frecuencia general (búsqueda)
PERFILES = "perfiles_web.json"                    # Perfiles de usuario y sus conteos individuales
PATRON_ALIAS = re.compile(r"(?=.*\w)[\w .\-]{2,30}")

SECCIONES = [
    "1 · Introducción del proyecto",
    "2 · Carga de Datos",
    "3 · Ordenación",
    "4 · Búsqueda",
    "5 · Reportes",
    "6 · Método Alfa",
    "7 · Fuentes",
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

/* Barra superior nativa de Streamlit (evita que corte el encabezado) */
header[data-testid="stHeader"] {
    background-color: rgba(255, 255, 255, 0.94) !important;
    backdrop-filter: blur(6px);
    border-bottom: 1px solid #EAE4DA;
}

/* Contenedor principal con margen superior seguro */
.block-container,
div[data-testid="stAppViewBlockContainer"] {
    padding-top: 4.1rem !important;
    padding-bottom: 2.5rem !important;
    max-width: 1280px;
}

/* Barra lateral */
section[data-testid="stSidebar"] {
    background-color: #F7F5F2;
    border-right: 2px solid #E2DCD2;
}
section[data-testid="stSidebar"] > div:first-child {
    padding-top: 3.3rem !important;
}
.sidebar-status {
    background-color: #FFFFFF;
    border: 1px solid #E2DCD2;
    border-left: 3.5px solid #A57F2C;
    border-radius: 5px;
    padding: 0.65rem 0.8rem;
    font-size: 0.82rem;
    color: #444444;
    line-height: 1.55;
}

/* Franja superior institucional (ancho completo) */
.top-strip {
    background: linear-gradient(90deg, #611232 0%, #4E0D28 100%);
    color: #FFFFFF;
    padding: 0.65rem 1.4rem;
    font-family: 'Montserrat', sans-serif;
    font-size: 0.84rem;
    font-weight: 600;
    letter-spacing: 0.4px;
    border-bottom: 3px solid #A57F2C;
    border-radius: 6px 6px 0 0;
    display: flex;
    align-items: center;
    justify-content: space-between;
    flex-wrap: wrap;
    gap: 10px;
}
.top-strip-left {
    display: flex;
    align-items: center;
    gap: 10px;
}
.top-strip-tag {
    background-color: rgba(255, 255, 255, 0.12);
    border: 1px solid rgba(243, 229, 171, 0.35);
    color: #F3E5AB;
    padding: 0.18rem 0.65rem;
    border-radius: 999px;
    font-size: 0.74rem;
    font-weight: 500;
    letter-spacing: 0.2px;
}

/* Encabezado principal conectado de borde a borde */
.banner {
    background: linear-gradient(135deg, #FAF9F7 0%, #F3EFEA 100%);
    border: 1px solid #DFD8CE;
    border-top: none;
    padding: 1.15rem 1.6rem;
    border-radius: 0 0 6px 6px;
    margin-bottom: 0.65rem;
    display: flex;
    align-items: center;
    justify-content: space-between;
    gap: 1.2rem;
    box-shadow: 0 2px 6px rgba(0, 0, 0, 0.03);
}
.banner h1 {
    color: #222222 !important;
    font-size: 1.62rem !important;
    font-weight: 700 !important;
    line-height: 1.25 !important;
    margin: 0 !important;
    padding: 0 !important;
}
.pleca-dorada {
    width: 56px;
    height: 4px;
    background-color: #A57F2C;
    margin: 0.5rem 0 0.5rem 0;
    border-radius: 2px;
}
.banner p {
    color: #545454 !important;
    margin: 0 !important;
    font-size: 0.93rem;
}

/* Barra de estado y contexto debajo del banner */
.status-bar {
    background-color: #FAF8F5;
    border: 1px solid #E2DCD2;
    border-left: 4px solid #1E5B4F;
    border-radius: 5px;
    padding: 0.48rem 0.95rem;
    font-size: 0.85rem;
    color: #444444;
    display: flex;
    align-items: center;
    justify-content: space-between;
    flex-wrap: wrap;
    gap: 8px;
}

/* Botón del menú de usuario (popover) */
div[data-testid="stPopover"] > button {
    background-color: #FAF8F5 !important;
    border: 1.5px solid #611232 !important;
    color: #611232 !important;
    border-radius: 5px !important;
    font-family: 'Montserrat', sans-serif !important;
    font-weight: 600 !important;
    min-height: 2.45rem !important;
}
div[data-testid="stPopover"] > button:hover {
    background-color: #FDF2F5 !important;
    border-color: #9B2247 !important;
    color: #9B2247 !important;
}

/* Encabezado y pie de página de acceso */
.login-header {
    background: linear-gradient(90deg, #611232 0%, #4E0D28 100%);
    border-bottom: 4px solid #A57F2C;
    padding: 1.35rem 1.8rem;
    border-radius: 6px;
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
    border-radius: 6px;
    margin-top: 2.2rem;
    font-size: 0.86rem;
}

/* Títulos de sección con acento dorado */
.seccion {
    color: #222222;
    font-size: 1.28rem;
    font-weight: 700;
    margin: 0.35rem 0 0.2rem 0;
}
.seccion-linea {
    width: 44px;
    height: 3.5px;
    background-color: #A57F2C;
    margin-bottom: 1rem;
    border-radius: 2px;
}

/* Zona de carga de archivos */
section[data-testid="stFileUploaderDropzone"] {
    background-color: #FCFBF9 !important;
    border: 1.5px dashed #A57F2C !important;
    border-radius: 6px !important;
}

/* Ficha de metadatos del archivo */
.meta-box {
    background-color: #FAF8F5;
    border: 1px solid #E2DCD2;
    border-left: 4px solid #611232;
    border-radius: 5px;
    padding: 0.85rem 1.1rem;
    margin: 0.65rem 0 0.85rem 0;
    font-size: 0.93rem;
    line-height: 1.65;
}

/* Tarjetas de métricas */
div[data-testid="stMetric"] {
    background-color: #FAFAFA;
    border: 1px solid #DCDCDC;
    border-left: 4px solid #611232;
    border-radius: 5px;
    padding: 0.65rem 0.95rem;
}

/* Botones estilo portal institucional */
div.stButton > button[kind="primary"],
div[data-testid="stFormSubmitButton"] > button[kind="primary"] {
    background-color: #611232 !important;
    border: 1px solid #611232 !important;
    color: #FFFFFF !important;
    border-radius: 5px !important;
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
    border-radius: 5px !important;
    font-family: 'Montserrat', sans-serif !important;
    font-weight: 600 !important;
}
div.stButton > button[kind="secondary"]:hover,
div[data-testid="stFormSubmitButton"] > button[kind="secondary"]:hover {
    background-color: #FDF2F5 !important;
}

@media (max-width: 768px) {
    .banner {
        flex-direction: column;
        align-items: flex-start;
    }
    .banner h1 {
        font-size: 1.35rem !important;
    }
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
    '<strong>Monitoreo hídrico y estructura en RAM:</strong> Carga dinámica desde archivo local (.txt / .csv)'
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

SVG_REPORTES = (
    '<svg width="150" height="58" viewBox="0 0 180 68" fill="none" xmlns="http://www.w3.org/2000/svg">'
    '<rect x="24" y="8" width="132" height="52" rx="5" fill="#FAF8F5" stroke="#D5CEC2" stroke-width="1.5"/>'
    '<rect x="36" y="18" width="46" height="7" rx="2" fill="#611232"/>'
    '<rect x="88" y="18" width="54" height="7" rx="2" fill="#A57F2C"/>'
    '<rect x="36" y="31" width="106" height="6" rx="2" fill="#DFD8CC"/>'
    '<rect x="36" y="43" width="76" height="6" rx="2" fill="#1E5B4F"/>'
    '<rect x="118" y="43" width="24" height="6" rx="2" fill="#9B2247"/>'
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

AYUDA = {
    "id_titulo_concesion": "Número entero de 6 dígitos",
    "volumen_extraido_m3": "Número entero en m³ (sin comas)",
    "fecha_concesion": "Fecha como número AAAAMMDD",
    "profundidad_pozo_m": "Número decimal exacto, con punto (ej. 120.5)",
    "caudal_litros_segundo": "Número decimal exacto, con punto (ej. 35.8)",
}
AYUDA_TEXTO = "Texto: no distingue mayúsculas ni acentos y acepta coincidencias parciales"


# ───────────── Utilidades de archivos, datos, contadores globales y perfiles ─────────────
_JSON_LOCK = threading.Lock()


def cargar_json(ruta, defecto):
    with _JSON_LOCK:
        if os.path.exists(ruta):
            try:
                with open(ruta, encoding="utf-8") as f:
                    return json.load(f)
            except Exception:
                pass
    return defecto


def guardar_json(ruta, obj):
    with _JSON_LOCK:
        tmp_ruta = f"{ruta}.tmp"
        try:
            with open(tmp_ruta, "w", encoding="utf-8") as f:
                json.dump(obj, f, ensure_ascii=False, indent=2)
            os.replace(tmp_ruta, ruta)
        except OSError:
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


def formatear_tamano_corto(num_bytes):
    if num_bytes < 1024:
        return f"{num_bytes:,} B"
    if num_bytes < 1024 * 1024:
        return f"{num_bytes / 1024:.2f} KB"
    return f"{num_bytes / (1024 * 1024):.2f} MB"


def parsear_bytes_local(nombre, raw, prefijo_origen=None):
    """Carga un archivo (.txt o .csv) desde bytes detectando codificación, encabezado y separador."""
    t0 = time.perf_counter_ns()
    tam = len(raw)
    ext = os.path.splitext(nombre)[1].lower()
    etiqueta_tipo = prefijo_origen or ("Archivo local (.CSV)" if ext == ".csv" else "Archivo local (.TXT)")

    try:
        texto = raw.decode("utf-8-sig")
        codif = "UTF-8"
    except UnicodeDecodeError:
        texto = raw.decode("latin-1", errors="replace")
        codif = "Latin-1"

    lineas_no_vacias = [ln for ln in texto.splitlines() if ln.strip()]
    if not lineas_no_vacias:
        raise ValueError("El archivo seleccionado está vacío.")

    muestra = "\n".join(lineas_no_vacias[:15])
    sep = None
    desc_sep = "espacios"
    try:
        dialecto = csv.Sniffer().sniff(muestra, delimiters=",;\t|")
        sep = dialecto.delimiter
        nombres_sep = {",": "coma (,)", ";": "punto y coma (;)", "\t": "tabulador", "|": "barra (|)"}
        desc_sep = nombres_sep.get(sep, repr(sep))
    except csv.Error:
        for candidato, nom_s in [("\t", "tabulador"), (";", "punto y coma (;)"), ("|", "barra (|)"), (",", "coma (,)")]:
            if candidato in muestra:
                sep = candidato
                desc_sep = nom_s
                break

    if sep is not None:
        df = pd.read_csv(io.StringIO(texto), sep=sep)
    else:
        df = pd.read_csv(io.StringIO(texto), sep=r"\s+", engine="python")

    df = df.dropna(how="all")
    if df.empty:
        raise ValueError("No se encontraron registros válidos en el archivo.")

    # Si la primera fila leída como cabecera son puros números, releer sin encabezado
    cols_num = pd.to_numeric(pd.Series([str(c).strip() for c in df.columns]), errors="coerce")
    if cols_num.notna().all():
        if sep is not None:
            df = pd.read_csv(io.StringIO(texto), sep=sep, header=None)
        else:
            df = pd.read_csv(io.StringIO(texto), sep=r"\s+", engine="python", header=None)
        df = df.dropna(how="all")
        df.columns = [f"Columna_{i + 1}" for i in range(df.shape[1])]

    campos = [str(c).strip() for c in df.columns]
    origen_completo = f"{etiqueta_tipo} · Separador: {desc_sep} · Codificación: {codif}"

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
            nombre=nombre,
            tamano=tam,
            origen=origen_completo,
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

    candidatos = [x[0] for x in claves_num] + [c for c in campos if c not in [x[0] for x in claves_num]]
    seleccion = candidatos[:3]
    claves = {i + 1: c for i, c in enumerate(seleccion)}
    metodos = {}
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

    t_ns = time.perf_counter_ns() - t0
    return dict(
        filas=filas,
        campos=campos,
        claves=claves,
        metodos=metodos,
        campos_texto=campos_texto,
        nombre=nombre,
        tamano=tam,
        origen=origen_completo,
        t_carga=t_ns,
        es_estandar=False,
    )


def parsear_archivo_local(uploaded_file):
    """Carga un archivo local (.txt o .csv) seleccionado mediante el cargador web."""
    return parsear_bytes_local(uploaded_file.name, uploaded_file.getvalue())


def cargar_muestra_incluida():
    """Carga la base de muestra incluida en el repositorio (o genera una de respaldo si no está en disco)."""
    base_dir = os.path.dirname(os.path.abspath(__file__))
    for candidato in ("Pozos_Riego_30000_local.csv", "Pozos_Riego_30000.csv"):
        for ruta in (candidato, os.path.join(base_dir, candidato)):
            if os.path.exists(ruta):
                with open(ruta, "rb") as f:
                    raw = f.read()
                return parsear_bytes_local(
                    os.path.basename(ruta),
                    raw,
                    prefijo_origen="Muestra incluida en repositorio (.CSV)",
                )

    # Respaldo sintético determinista de 1,000 registros con esquema REPDA si no hay CSV en disco
    rng = random.Random(2026)
    estados_mun = [
        ("Morelos", "Cuernavaca"), ("Jalisco", "Autlán de Navarro"), ("Sinaloa", "Culiacán"),
        ("Sonora", "Cajeme"), ("Guanajuato", "Irapuato"), ("Chihuahua", "Delicias"),
    ]
    estatus_ops = ["Activo", "Activo", "Activo", "Mantenimiento", "Suspendido"]
    buf = io.StringIO()
    writer = csv.writer(buf)
    writer.writerow(pp.CAMPOS)
    for idx in range(1, 1001):
        est, mun = rng.choice(estados_mun)
        vol = rng.randint(5000, 450000)
        fecha = rng.randint(1995, 2025) * 10000 + rng.randint(1, 12) * 100 + rng.randint(1, 28)
        prof = round(rng.uniform(25.0, 420.0), 1)
        caudal = round(vol / (365 * 12 * 3.6), 1)
        writer.writerow([
            100000 + idx, vol, fecha, f"TITULAR AGRICOLA {idx:04d}",
            est, mun, prof, rng.choice(estatus_ops), caudal, "Agrícola",
        ])
    raw_syn = buf.getvalue().encode("utf-8")
    return parsear_bytes_local(
        "Pozos_Riego_Muestra_1000.csv",
        raw_syn,
        prefijo_origen="Muestra de respaldo en memoria (.CSV)",
    )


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
        "dataset", "ultimo_upload", "modo_carga",
        "sb_seccion_desplegable", "menu_usuario_opcion",
        "num_preview_datos", "num_preview_menu", "num_ord_preview",
        "uploader_datos_local",
    ]
    for clave in claves_borrar:
        st.session_state.pop(clave, None)
    st.session_state["dataset"] = None
    st.session_state["modo_carga"] = None
    st.session_state["seccion_activa"] = SECCIONES[0]
    st.session_state["sb_seccion_desplegable"] = SECCIONES[0]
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
ss.setdefault("dataset", None)
ss.setdefault("modo_carga", None)
ss.setdefault("n_preview", 30)
ss.setdefault("n_ord_preview", 30)
ss.setdefault("seccion_activa", SECCIONES[0])
ss.setdefault("sb_seccion_desplegable", ss["seccion_activa"])


def _sync_preview_datos():
    ss.n_preview = int(ss.num_preview_datos)


def _sync_preview_menu():
    ss.n_preview = int(ss.num_preview_menu)


def _sync_ord_preview():
    ss.n_ord_preview = int(ss.num_ord_preview)


def ir_a_seccion(destino):
    ss["sb_seccion_desplegable"] = destino
    ss["seccion_activa"] = destino


def construir_matriz_elegibilidad(ds):
    filas_mat = []
    for k, campo in ds["claves"].items():
        idx = ds["campos"].index(campo)
        mets = ds["metodos"][k]
        if campo in ds["campos_texto"]:
            tipo_txt = "Texto"
        elif ds["filas"] and isinstance(ds["filas"][0][idx], int):
            tipo_txt = "Entero"
        else:
            tipo_txt = "Decimal"

        if "Counting Sort" in mets:
            criterio = "Entero no negativo acotado (≤ 2,000,000): distribución sin comparaciones"
        elif "Radix Sort" in mets:
            criterio = "Entero amplio (> 2,000,000): distribución por dígitos/cubetas y comparación O(n log n)"
        elif "Bucket Sort" in mets:
            criterio = "Valor numérico continuo/sesgado: distribución por cubetas logarítmicas"
        elif tipo_txt == "Texto":
            criterio = "Campo de texto: ordenamiento por comparación O(n log n)"
        else:
            criterio = "Clave numérica/fecha (AAAAMMDD): ordenamiento por comparación O(n log n)"

        filas_mat.append({
            "Clave": f"Clave {k}",
            "Campo": campo,
            "Tipo": tipo_txt,
            "Algoritmos elegibles": ", ".join(mets),
            "Criterio técnico": criterio,
        })
    return pd.DataFrame(filas_mat)


def obtener_muestras_campo(base, idx_b, seed, n=4):
    if not base:
        return []
    rng = random.Random(seed)
    total = len(base)
    indices = list(range(total)) if total <= 80 else [rng.randrange(total) for _ in range(80)]
    if total <= 80:
        rng.shuffle(indices)
    vistos = []
    vistos_norm = set()
    for i in indices:
        val = base[i][idx_b]
        txt = str(val).strip()
        if txt and txt not in vistos_norm:
            vistos_norm.add(txt)
            vistos.append(txt)
            if len(vistos) >= n:
                break
    return vistos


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
        '<strong>Equipo 6:</strong> Leonardo Mendoza Santana y Ricardo Ulises Ojeda Galván &nbsp;|&nbsp; '
        '<strong>IA utilizada:</strong> Claude (Anthropic) y Gemini (Google)'
        '</div>',
        unsafe_allow_html=True,
    )
    st.stop()

# ───────────── Menú Lateral Desplegable (Secciones) ─────────────
activo = perfiles_global().get(ss.get("perfil"))
nombre_usuario = activo["nombre"] if activo else (ss.get("usuario_nombre") or "Invitado")
ds = ss.get("dataset")

with st.sidebar:
    st.markdown(
        f'<div style="background:linear-gradient(90deg, #611232 0%, #4E0D28 100%); color:#FFFFFF; '
        f'padding:0.8rem 0.95rem; border-radius:6px; border-bottom:3px solid #A57F2C; '
        f'margin-bottom:0.95rem; display:flex; align-items:center; gap:9px;">'
        f'{SVG_EMBLEMA_MINI}'
        f'<div><div style="font-family:Montserrat,sans-serif; font-weight:700; font-size:0.92rem;">PROYECTO 5</div>'
        f'<div style="font-size:0.76rem; color:#F3E5AB;">Menú de secciones</div></div></div>',
        unsafe_allow_html=True,
    )
    vista = st.selectbox(
        "Seleccionar sección",
        SECCIONES,
        key="sb_seccion_desplegable",
    )
    ss.seccion_activa = vista
    st.divider()
    estado_arch_sb = f"{ds['nombre']} ({len(ds['filas']):,} reg.)" if ds is not None else "Ninguno (subir en 2 · Carga de Datos)"
    st.markdown(
        f'<div class="sidebar-status">'
        f'<div><strong>Usuario activo:</strong> {nombre_usuario}</div>'
        f'<div style="margin-top:0.25rem;"><strong>Archivo en RAM:</strong> {estado_arch_sb}</div>'
        f'</div>',
        unsafe_allow_html=True,
    )

# ───────────── Encabezado Institucional Unificado y Menú de Usuario ─────────────
st.markdown(
    f'<div class="top-strip">'
    f'<div class="top-strip-left">{SVG_EMBLEMA_MINI}'
    f'<span>MÉTODOS DE ORDENAMIENTO Y BÚSQUEDA · PROYECTO 5</span></div>'
    f'<span class="top-strip-tag">Gestión hídrica · Memoria RAM</span>'
    f'</div>'
    f'<div class="banner">'
    f'<div>'
    f'<h1>Distribución y monitoreo de pozos de riego agrícola</h1>'
    f'<div class="pleca-dorada"></div>'
    f'<p>Análisis comparativo de algoritmos de ordenamiento y búsqueda en memoria RAM</p>'
    f'</div>'
    f'<div>{SVG_BANNER_DER}</div>'
    f'</div>',
    unsafe_allow_html=True,
)

col_status, col_user = st.columns([4.6, 1.4], vertical_alignment="center")
with col_status:
    info_ds_barra = (
        f"<strong>Base en RAM:</strong> {ds['nombre']} ({len(ds['filas']):,} registros)"
        if ds is not None
        else "<strong>Base en RAM:</strong> Sin archivo cargado"
    )
    st.markdown(
        f'<div class="status-bar">'
        f'<span><strong>Sección:</strong> {vista}</span>'
        f'<span>{info_ds_barra}</span>'
        f'</div>',
        unsafe_allow_html=True,
    )

with col_user:
    menu_contenedor = st.popover(f"👤 {nombre_usuario}", use_container_width=True) \
        if hasattr(st, "popover") else st.expander(f"👤 {nombre_usuario}")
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
            if ds is not None:
                st.number_input(
                    "Registros en vista previa (inicio/fin)",
                    min_value=1, max_value=max(1, len(ds["filas"])),
                    value=min(ss.n_preview, max(1, len(ds["filas"]))), step=5,
                    key="num_preview_menu", on_change=_sync_preview_menu
                )
            else:
                st.caption("Carga un archivo local en «2 · Carga de Datos» para ajustar la vista previa.")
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
                "- **1 · Introducción del proyecto:** Contexto y estructura de datos.\n"
                "- **2 · Carga de Datos:** Sube tu archivo local `.txt` o `.csv` en RAM.\n"
                "- **3 · Ordenación:** Sortea campo clave (1–3) y algoritmo.\n"
                "- **4 · Búsqueda:** Sortea búsqueda Lineal o Binaria (requiere ordenación previa).\n"
                "- **5 · Reportes:** Consulta y descarga los registros y resúmenes de la sesión.\n"
                "- **6 · Método Alfa:** Consulta los algoritmos más seleccionados de ordenación y búsqueda.\n"
                "- **7 · Fuentes:** Referencias de datos, software e IA utilizada."
            )

        st.divider()
        if st.button("SALIR", type="primary", use_container_width=True, key="btn_salir_usuario"):
            cerrar_sesion()
            st.rerun()

st.write("")

# ───────────────────────────── 1 · Introducción del proyecto ─────────────────────────────
if vista == "1 · Introducción del proyecto":
    seccion("Introducción del proyecto")
    with st.container(border=True):
        col_intro_txt, col_intro_img = st.columns([1.45, 1], vertical_alignment="center")
        with col_intro_txt:
            st.markdown(
                "Esta aplicación web analiza en **memoria RAM** títulos de concesión de pozos destinados al riego "
                "agrícola (esquema **REPDA / CONAGUA**), así como cualquier conjunto de datos tabular cargado por el "
                "usuario en formato **`.txt` o `.csv`**.\n\n"
                "El sistema permite cargar dinámicamente un archivo local mostrando su nombre, tamaño, origen y "
                "tiempo de lectura en nanosegundos; **ordenar** los registros mediante un disparador aleatorio que "
                "sortea tanto el campo clave como el algoritmo aplicable (**Radix Sort, Counting Sort, Bucket Sort, "
                "Quick Sort, Merge Sort o Heap Sort**); y ejecutar búsquedas (**Lineal o Binaria**) también sorteadas "
                "de manera independiente.\n\n"
                "Cada ejecución mide tiempo en **nanosegundos**, comparaciones e intercambios/movimientos, "
                "consolidando los resultados en la sección de **Reportes** y determinando el algoritmo dominante "
                "(**Método Alfa**)."
            )
        with col_intro_img:
            st.markdown(SVG_POZOS_DATOS, unsafe_allow_html=True)

    st.subheader("Flujo de operación del sistema")
    c_f1, c_f2, c_f3 = st.columns(3)
    with c_f1:
        with st.container(border=True):
            st.markdown("**1. Carga de Datos**")
            st.caption("Selecciona y sube un archivo `.txt` o `.csv` desde tu equipo. El sistema detecta "
                       "automáticamente codificación, separador y columnas para cargarlo en memoria RAM.")
    with c_f2:
        with st.container(border=True):
            st.markdown("**2. Ordenación y Búsqueda**")
            st.caption("Ejecuta el sorteo aleatorio de campo clave y algoritmo de ordenamiento, y realiza búsquedas "
                       "lineales o binarias midiendo rendimiento en nanosegundos.")
    with c_f3:
        with st.container(border=True):
            st.markdown("**3. Reportes y Método Alfa**")
            st.caption("Consulta las gráficas comparativas y descarga en CSV los registros y resúmenes de la sesión "
                       "en «Reportes», y revisa los algoritmos más frecuentes en «Método Alfa».")

    st.subheader("Esquema de referencia REPDA / CONAGUA (10 campos)")
    st.markdown(
        "Cuando se carga el archivo de concesiones de pozos de riego agrícola (`Pozos_Riego_30000_local.csv`), "
        "los datos combinan campos oficiales del **Registro Público de Derechos de Agua (REPDA)** con variables "
        "operativas simuladas para completar el monitoreo hidráulico:"
    )
    st.dataframe(pd.DataFrame([
        ("id_titulo_concesion", "Real", "Campo Clave 1 · Folio numérico del número de título"),
        ("volumen_extraido_m3", "Real", "Campo Clave 2 · Volumen de extracción anual (m³)"),
        ("fecha_concesion", "Real", "Campo Clave 3 · Fecha de registro del título (AAAAMMDD)"),
        ("nombre_titular", "Real", "Informativo · Titular de la concesión"),
        ("estado", "Real", "Informativo · Entidad federativa tomada de la clave del título"),
        ("uso_principal", "Real", "Informativo · Uso agrícola"),
        ("municipio", "Simulado", "Informativo · Municipio agrícola del estado asignado al azar"),
        ("profundidad_pozo_m", "Simulado", "Informativo · Valor aleatorio entre 15 y 450 m"),
        ("estatus_pozo", "Simulado", "Informativo · Activo, Mantenimiento, Suspendido o Clausurado"),
        ("caudal_litros_segundo", "Simulado", "Informativo · Estimado a partir del volumen anual (12 h/día de bombeo)"),
    ], columns=["Campo", "Origen", "Rol y detalle"]), hide_index=True, use_container_width=True)

    st.write("")
    _, col_next_1 = st.columns([3.2, 1.8])
    col_next_1.button(
        "Continuar a 2 · Carga de Datos →",
        type="primary",
        use_container_width=True,
        key="nav_1_to_2",
        on_click=ir_a_seccion,
        args=("2 · Carga de Datos",),
    )

# ───────────────────────────── 2 · Carga de Datos ─────────────────────────────
elif vista == "2 · Carga de Datos":
    seccion("Carga de datos en memoria RAM")

    with st.container(border=True):
        st.subheader("Carga de archivo local y metadatos")
        archivo_subido = st.file_uploader(
            "Seleccionar y cargar el archivo local de datos (.txt / .csv)",
            type=["txt", "csv"],
            key="uploader_datos_local",
            help="Selecciona un archivo .txt o .csv desde tu equipo para cargarlo en memoria RAM.",
        )

        # Gestión determinista entre archivo subido y muestra incluida
        if archivo_subido is not None and ss.get("ultimo_upload") != (archivo_subido.name, archivo_subido.size):
            try:
                ss.dataset = parsear_archivo_local(archivo_subido)
                ss.ultimo_upload = (archivo_subido.name, archivo_subido.size)
                ss.modo_carga = "upload"
                ss.pop("orden", None)
                ss.resultado = None
                ss.n_preview = min(30, len(ss.dataset["filas"]))
                ds = ss.dataset
            except Exception as exc:
                st.error(f"No se pudo procesar el archivo seleccionado: {exc}")
        elif archivo_subido is None and ss.get("modo_carga") == "upload":
            ss.dataset = None
            ss.pop("ultimo_upload", None)
            ss.modo_carga = None
            ss.pop("orden", None)
            ss.resultado = None
            ds = None

        if ds is None:
            st.info("No hay ninguna base de datos cargada. Selecciona y sube un archivo local (`.txt` o `.csv`), "
                    "o utiliza la muestra incluida para probar el sistema de inmediato.")
            col_m_txt, col_m_btn = st.columns([2.9, 1.7], vertical_alignment="center")
            col_m_txt.caption("¿No tienes un archivo `.csv` o `.txt` a la mano en este dispositivo?")
            if col_m_btn.button("Cargar muestra incluida (30,000 reg.)", key="btn_cargar_muestra",
                                use_container_width=True):
                try:
                    ss.dataset = cargar_muestra_incluida()
                    ss.ultimo_upload = None
                    ss.modo_carga = "muestra"
                    ss.pop("orden", None)
                    ss.resultado = None
                    ss.n_preview = min(30, len(ss.dataset["filas"]))
                    st.rerun()
                except Exception as exc:
                    st.error(f"No se pudo cargar la muestra incluida: {exc}")

            st.markdown(
                '<div class="meta-box">'
                '<strong>Nombre del archivo:</strong> Sin archivo seleccionado<br>'
                '<strong>Tamaño:</strong> —<br>'
                '<strong>Origen:</strong> Pendiente de carga por el usuario'
                '</div>',
                unsafe_allow_html=True,
            )
        else:
            st.markdown(
                f'<div class="meta-box">'
                f'<strong>Nombre del archivo:</strong> {ds["nombre"]}<br>'
                f'<strong>Tamaño:</strong> {formatear_tamano(ds["tamano"])}<br>'
                f'<strong>Origen:</strong> {ds["origen"]}'
                f'</div>',
                unsafe_allow_html=True,
            )

            m1, m2, m3, m4 = st.columns(4)
            m1.metric("Registros en RAM", f"{len(ds['filas']):,}")
            m2.metric("Columnas detectadas", f"{len(ds['campos'])}")
            m3.metric("Tamaño", formatear_tamano_corto(ds["tamano"]))
            m4.metric("Tiempo de carga (ns)", f"{ds['t_carga']:,}")

            if ss.get("modo_carga") == "upload" and archivo_subido is not None:
                _, col_remedir = st.columns([3.4, 1.4])
                if col_remedir.button("Medir la carga de nuevo", key="btn_carga", use_container_width=True):
                    ss.dataset = parsear_archivo_local(archivo_subido)
                    st.rerun()
            elif ss.get("modo_carga") == "muestra":
                _, col_quitar, col_remedir = st.columns([2.2, 1.3, 1.3])
                if col_quitar.button("Quitar muestra de RAM", key="btn_quitar_muestra", use_container_width=True):
                    ss.dataset = None
                    ss.modo_carga = None
                    ss.pop("orden", None)
                    ss.resultado = None
                    st.rerun()
                if col_remedir.button("Medir la carga de nuevo", key="btn_carga_muestra", use_container_width=True):
                    ss.dataset = cargar_muestra_incluida()
                    st.rerun()

    if ds is not None:
        if not ds["es_estandar"]:
            with st.expander("Estructura y campos clave detectados en el archivo personalizado"):
                roles_inv = {v: f"Campo Clave {k}" for k, v in ds["claves"].items()}
                filas_esq = [
                    (c, roles_inv.get(c, "Informativo"), "Texto" if c in ds["campos_texto"] else "Numérico",
                     ds["origen"])
                    for c in ds["campos"]
                ]
                st.dataframe(pd.DataFrame(filas_esq, columns=["Campo", "Rol asignado", "Tipo", "Origen"]),
                             hide_index=True, use_container_width=True)

        col_ok_msg, col_next_2 = st.columns([3.3, 1.7], vertical_alignment="center")
        with col_ok_msg:
            st.success(
                f"Se cargaron **{len(ds['filas']):,}** registros en memoria RAM desde **{ds['nombre']}** "
                f"en **{ds['t_carga']:,} nanosegundos**."
            )
        with col_next_2:
            st.button(
                "Continuar a 3 · Ordenación →",
                type="primary",
                use_container_width=True,
                key="nav_2_to_3",
                on_click=ir_a_seccion,
                args=("3 · Ordenación",),
            )

        st.divider()
        total_regs = len(ds["filas"])
        n_actual = min(max(1, ss.n_preview), max(1, total_regs))
        ss.n_preview = n_actual

        col_cant, _ = st.columns([1.6, 2.4])
        with col_cant:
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

# ───────────────────────────── 3 · Ordenación ─────────────────────────────
elif vista == "3 · Ordenación":
    seccion("Disparador aleatorio de ordenación", SVG_ORDENACION)
    if ds is None:
        st.warning("No hay ninguna base de datos cargada en memoria RAM. Ve a la sección **«2 · Carga de Datos»** y "
                   "sube un archivo local (`.txt` o `.csv`) o carga la muestra incluida para ejecutar la ordenación.")
        st.button(
            "Ir a 2 · Carga de Datos →",
            type="primary",
            key="nav_3_to_2",
            on_click=ir_a_seccion,
            args=("2 · Carga de Datos",),
        )
    else:
        st.write(f"Al pulsar el botón se sortea el campo clave (1 a {len(ds['claves'])}) y el método de ordenamiento "
                 f"que le corresponde sobre los **{len(ds['filas']):,}** registros cargados en RAM.")

        with st.expander("Ver matriz de campos clave y algoritmos aplicables"):
            st.dataframe(construir_matriz_elegibilidad(ds), hide_index=True, use_container_width=True)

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

            col_cant_ord, col_dl_ord, _ = st.columns([1.5, 1.6, 1.3], vertical_alignment="bottom")
            with col_cant_ord:
                st.number_input(
                    "Cantidad de registros ordenados a visualizar",
                    min_value=1, max_value=len(o["datos"]),
                    value=min(ss.n_ord_preview, len(o["datos"])), step=5,
                    key="num_ord_preview", on_change=_sync_ord_preview
                )
            with col_dl_ord:
                nombre_csv_ord = f"ordenado_{o['campo']}_{o['metodo'].lower().replace(' ', '_')}.csv"
                st.download_button(
                    "Descargar base ordenada (CSV)",
                    a_df(o["datos"], o["campos"]).to_csv(index=False).encode("utf-8-sig"),
                    nombre_csv_ord,
                    "text/csv",
                    use_container_width=True,
                )
            n_op = min(ss.n_ord_preview, len(o["datos"]))

            f1, f2 = st.columns(2)
            f1.markdown(f"**Primeros {n_op:,} ordenados**")
            f1.dataframe(a_df(o["datos"][:n_op], o["campos"]), hide_index=True, use_container_width=True)
            f2.markdown(f"**Últimos {n_op:,} ordenados**")
            f2.dataframe(a_df(o["datos"][-n_op:], o["campos"]), hide_index=True, use_container_width=True)

            st.write("")
            nav_o1, nav_o2, _ = st.columns([1.6, 1.5, 1.9])
            nav_o1.button(
                "Continuar a 4 · Búsqueda →",
                type="primary",
                use_container_width=True,
                key="nav_3_to_4",
                on_click=ir_a_seccion,
                args=("4 · Búsqueda",),
            )
            nav_o2.button(
                "Ver 5 · Reportes →",
                type="secondary",
                use_container_width=True,
                key="nav_3_to_5",
                on_click=ir_a_seccion,
                args=("5 · Reportes",),
            )

# ───────────────────────────── 4 · Búsqueda ─────────────────────────────
elif vista == "4 · Búsqueda":
    seccion("Disparador aleatorio de búsqueda", SVG_BUSQUEDA)
    if ds is None:
        st.warning("No hay ninguna base de datos cargada en memoria RAM. Ve a la sección **«2 · Carga de Datos»** y "
                   "sube un archivo local (`.txt` o `.csv`) o carga la muestra incluida para ejecutar la búsqueda.")
        st.button(
            "Ir a 2 · Carga de Datos →",
            type="primary",
            key="nav_4_to_2",
            on_click=ir_a_seccion,
            args=("2 · Carga de Datos",),
        )
    else:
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
                           "sección «3 · Ordenación» y regresa aquí.")
                st.button(
                    "Ir a 3 · Ordenación →",
                    type="primary",
                    key="nav_4_to_3",
                    on_click=ir_a_seccion,
                    args=("3 · Ordenación",),
                )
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
                seed_muestras = n_b * 1000 + n_e + sum(ord(ch) for ch in campo_b)
                muestras_reales = obtener_muestras_campo(base, idx_b, seed_muestras, n=4)
                ejemplo = muestras_reales[0] if muestras_reales else ""
                ayuda_txt = AYUDA_TEXTO if es_texto else AYUDA.get(campo_b, "Valor numérico exacto")
                st.caption("Formato esperado: " + ayuda_txt)

                input_key = f"valor_{n_b}_{n_e}_{campo_b}"
                if muestras_reales:
                    st.caption("Datos reales disponibles en este campo (haz clic para rellenar el buscador):")
                    cols_ej = st.columns(len(muestras_reales) + 1)
                    for idx_ej, val_ej in enumerate(muestras_reales):
                        etiqueta_ej = val_ej if len(val_ej) <= 22 else val_ej[:20] + "…"
                        if cols_ej[idx_ej].button(etiqueta_ej, key=f"ej_{n_b}_{n_e}_{campo_b}_{idx_ej}",
                                                  use_container_width=True, help=f"Usar: {val_ej}"):
                            ss[input_key] = val_ej
                            st.rerun()
                    if cols_ej[-1].button("🎲 Otro al azar", key=f"ej_azar_{n_b}_{n_e}_{campo_b}",
                                          use_container_width=True, help="Seleccionar otro registro existente al azar"):
                        ss[input_key] = str(random.choice(base)[idx_b])
                        st.rerun()

                with st.form(f"form_busqueda_{n_b}_{n_e}"):
                    valor_txt = st.text_input(f"Dato a buscar en {campo_b}", placeholder=f"ej. {ejemplo}",
                                              key=input_key)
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
                        st.caption("Sin resultados: revisa el formato o selecciona alguno de los datos reales sugeridos arriba.")

        st.write("")
        _, col_nav_5 = st.columns([3.4, 1.6])
        col_nav_5.button(
            "Continuar a 5 · Reportes →",
            type="primary" if ss.get("resultado") else "secondary",
            use_container_width=True,
            key="nav_4_to_5",
            on_click=ir_a_seccion,
            args=("5 · Reportes",),
        )

# ───────────────────────────── 5 · Reportes ─────────────────────────────
elif vista == "5 · Reportes":
    seccion("Reportes de ejecución de la sesión", SVG_REPORTES)
    st.write("Consulta las métricas, gráficas comparativas y descargas en CSV de las ordenaciones y búsquedas "
             "realizadas durante esta sesión.")

    regs_ord = ss.get("registro", [])
    regs_busq = ss.get("registro_busqueda", [])

    r_m1, r_m2, r_m3 = st.columns(3)
    r_m1.metric("Ordenaciones en sesión", f"{len(regs_ord):,}")
    r_m2.metric("Búsquedas en sesión", f"{len(regs_busq):,}")
    r_m3.metric("Archivo activo", ds["nombre"] if ds is not None else "Sin archivo")

    st.divider()
    st.subheader("1. Reportes de Ordenación")
    if not regs_ord:
        st.info("Aún no se ha ejecutado ninguna ordenación en esta sesión. Ve a **«3 · Ordenación»** para generar "
                "registros.")
    else:
        st.markdown("**Registro de ejecuciones de ordenación**")
        df_reg_ord = pd.DataFrame(regs_ord)
        st.dataframe(df_reg_ord, hide_index=True, use_container_width=True)

        st.markdown("**Resumen estadístico por método de ordenamiento (esta sesión)**")
        est_ord = pd.DataFrame(ss.stats)
        resumen_ord = est_ord.groupby("Método").agg(
            Veces=("t", "size"),
            **{
                "Tiempo promedio (ns)": ("t", "mean"),
                "Tiempo mínimo (ns)": ("t", "min"),
                "Tiempo máximo (ns)": ("t", "max"),
                "Comparaciones (prom.)": ("c", "mean"),
                "Movimientos (prom.)": ("m", "mean"),
            },
        ).round(0).astype(int).reset_index()
        st.dataframe(resumen_ord, hide_index=True, use_container_width=True)

        st.markdown("**Comparativa visual de rendimiento (ordenación)**")
        g_o1, g_o2 = st.columns(2)
        with g_o1:
            st.caption("Tiempo promedio de ejecución (ns)")
            st.bar_chart(resumen_ord.set_index("Método")[["Tiempo promedio (ns)"]], color="#611232")
        with g_o2:
            st.caption("Comparaciones vs. Movimientos promedio")
            st.bar_chart(
                resumen_ord.set_index("Método")[["Comparaciones (prom.)", "Movimientos (prom.)"]],
                color=["#A57F2C", "#1E5B4F"],
            )

        dl1, dl2, _ = st.columns([1.4, 1.4, 1.2])
        dl1.download_button(
            "Descargar registro de ordenación (CSV)",
            df_reg_ord.to_csv(index=False).encode("utf-8-sig"),
            "reporte_ordenacion_ejecuciones.csv",
            "text/csv",
            use_container_width=True,
        )
        dl2.download_button(
            "Descargar resumen de ordenación (CSV)",
            resumen_ord.to_csv(index=False).encode("utf-8-sig"),
            "reporte_ordenacion_resumen.csv",
            "text/csv",
            use_container_width=True,
        )

    st.divider()
    st.subheader("2. Reportes de Búsqueda")
    if not regs_busq:
        st.info("Aún no se ha ejecutado ninguna búsqueda en esta sesión. Ve a **«4 · Búsqueda»** para generar "
                "registros.")
    else:
        st.markdown("**Registro de ejecuciones de búsqueda**")
        df_reg_busq = pd.DataFrame(regs_busq)
        st.dataframe(df_reg_busq, hide_index=True, use_container_width=True)

        st.markdown("**Resumen estadístico por método de búsqueda (esta sesión)**")
        est_busq = pd.DataFrame(ss.stats_busqueda)
        resumen_busq = est_busq.groupby("Método").agg(
            Veces=("t", "size"),
            **{
                "Tiempo promedio (ns)": ("t", "mean"),
                "Tiempo mínimo (ns)": ("t", "min"),
                "Tiempo máximo (ns)": ("t", "max"),
                "Comparaciones (prom.)": ("c", "mean"),
            },
        ).round(0).astype(int).reset_index()
        st.dataframe(resumen_busq, hide_index=True, use_container_width=True)

        st.markdown("**Comparativa visual de rendimiento (búsqueda)**")
        g_b1, g_b2 = st.columns(2)
        with g_b1:
            st.caption("Tiempo promedio de búsqueda (ns)")
            st.bar_chart(resumen_busq.set_index("Método")[["Tiempo promedio (ns)"]], color="#611232")
        with g_b2:
            st.caption("Comparaciones promedio por búsqueda")
            st.bar_chart(resumen_busq.set_index("Método")[["Comparaciones (prom.)"]], color="#1E5B4F")

        db1, db2, _ = st.columns([1.4, 1.4, 1.2])
        db1.download_button(
            "Descargar registro de búsqueda (CSV)",
            df_reg_busq.to_csv(index=False).encode("utf-8-sig"),
            "reporte_busqueda_ejecuciones.csv",
            "text/csv",
            use_container_width=True,
        )
        db2.download_button(
            "Descargar resumen de búsqueda (CSV)",
            resumen_busq.to_csv(index=False).encode("utf-8-sig"),
            "reporte_busqueda_resumen.csv",
            "text/csv",
            use_container_width=True,
        )

    st.write("")
    _, col_nav_6 = st.columns([3.2, 1.8])
    col_nav_6.button(
        "Continuar a 6 · Método Alfa →",
        type="primary",
        use_container_width=True,
        key="nav_5_to_6",
        on_click=ir_a_seccion,
        args=("6 · Método Alfa",),
    )

# ───────────────────────────── 6 · Método Alfa ─────────────────────────────
elif vista == "6 · Método Alfa":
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

    st.write("")
    _, col_nav_7 = st.columns([3.2, 1.8])
    col_nav_7.button(
        "Continuar a 7 · Fuentes →",
        type="primary",
        use_container_width=True,
        key="nav_6_to_7",
        on_click=ir_a_seccion,
        args=("7 · Fuentes",),
    )

# ───────────────────────────── 7 · Fuentes ─────────────────────────────
elif vista == "7 · Fuentes":
    seccion("Fuentes y recursos utilizados")

    st.subheader("Fuentes de datos")
    st.markdown(
        "- Comisión Nacional del Agua [CONAGUA]. (s. f.). *Registro Público de Derechos de Agua (REPDA)*. "
        "Gobierno de México. Reporte de títulos de concesión (`ReporteRepda.csv`). "
        "[https://www.gob.mx/conagua](https://www.gob.mx/conagua)\n"
        "- Gobierno de México. (s. f.). *Catálogo de Datos Abiertos del Gobierno Federal*. "
        "[https://www.datos.gob.mx/](https://www.datos.gob.mx/)"
    )
    st.caption("Los campos municipio, profundidad, estatus y caudal del pozo no provienen de estas fuentes: "
               "fueron simulados (ver «Esquema de referencia REPDA / CONAGUA» en la sección 1).")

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
        "[https://claude.ai](https://claude.ai)\n"
        "- Google. (2026). *Gemini* [Asistente de inteligencia artificial]. "
        "[https://gemini.google.com](https://gemini.google.com)"
    )
    st.markdown(
        "- **Claude (Anthropic):** Se utilizó en las etapas iniciales del proyecto para analizar el documento de "
        "requerimientos, identificar los campos del Excel y mapearlos a las columnas del REPDA, escribir los "
        "scripts iniciales en Python, implementar los algoritmos de ordenamiento (Radix, Counting, Bucket, Quick, "
        "Merge y Heap Sort) y de búsqueda (lineal y binaria) con medición en nanosegundos, estructurar la primera "
        "versión de la interfaz web con Streamlit y el sistema de perfiles, y preparar el despliegue inicial.\n"
        "- **Gemini (Google):** Se utilizó para escalar la base de datos a 30,000 registros sin duplicados, "
        "implementar la carga dinámica de archivos locales (`.txt` y `.csv`) en memoria RAM con detección "
        "automática de separadores, codificación y metadatos (nombre, tamaño y origen), configurar el inicio de "
        "sesión sin base precargada, reestructurar las secciones de la interfaz (separando la introducción, "
        "centralizando los reportes de ejecución y depurando vistas) y refinar el control de visualización de datos."
    )

    st.write("")
    _, col_nav_inicio = st.columns([3.2, 1.8])
    col_nav_inicio.button(
        "Volver a 1 · Introducción del proyecto",
        type="secondary",
        use_container_width=True,
        key="nav_7_to_1",
        on_click=ir_a_seccion,
        args=("1 · Introducción del proyecto",),
    )

st.markdown(
    '<div class="inst-footer">'
    'Proyecto 5 · Métodos de Ordenamiento y Búsqueda &nbsp;|&nbsp; '
    '<strong>Equipo 6:</strong> Leonardo Mendoza Santana y Ricardo Ulises Ojeda Galván &nbsp;|&nbsp; '
    '<strong>IA utilizada:</strong> Claude (Anthropic) y Gemini (Google)'
    '</div>',
    unsafe_allow_html=True,
)
