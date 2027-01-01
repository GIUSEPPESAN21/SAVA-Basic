"""Piezas visuales compartidas (solo interfaz, sin lógica de negocio).

Identidad de SAVA Software tomada del sitio oficial: tipografía Inter,
azul #1D4ED8, grafito #0D1117 y verde WhatsApp #25D366; o el color acordado
con el cliente (`core/paleta.py`). Todo es HTML/CSS
estático y liviano; solo se usan selectores `data-testid` estables de
Streamlit y clases propias `.sb-*`.
"""
from __future__ import annotations

import base64
from functools import cache
from html import escape
from pathlib import Path

import streamlit as st

from core import paleta as pal
from core import sava
from views import marca, marca_cliente, tarjetas

# Los colores son variables: cada negocio trae las suyas (`core/paleta.py`); sin marca propia, el azul de SAVA.
AZUL = "var(--sb-primario)"
AZUL_OSCURO = "var(--sb-oscuro)"
AZUL_SUAVE = "var(--sb-suave)"
AZUL_CLARO = "var(--sb-claro)"
TINTA = "var(--sb-tinta)"
GRIS = "var(--sb-gris)"
LINEA = "var(--sb-linea)"
VERDE_WA = "#25D366"

_RAIZ = Path(__file__).resolve().parent.parent / "assets"

# Ícono de chat como imagen (Streamlit no deja pasar <svg> dentro de st.html).
_ICONO_CHAT_SVG = (
    "<svg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 24 24'><path fill='white' d='M12 2a10 10 0 0 0-8.6 "
    "15.1L2 22l5-1.3A10 10 0 1 0 12 2zm0 18.2a8.2 8.2 0 0 1-4.2-1.1l-.3-.2-3 .8.8-2.9-.2-.3A8.2 8.2 0 1 1 12 "
    "20.2z'/><path fill='white' d='M16.5 14.1c-.2-.1-1.5-.7-1.7-.8-.2-.1-.4-.1-.6.1l-.8 1c-.1.2-.3.2-.5.1a6.7 "
    "6.7 0 0 1-3.3-2.9c-.2-.4.2-.4.7-1.3.1-.2 0-.3 0-.4l-.8-1.8c-.2-.5-.4-.4-.6-.4h-.5a1 1 0 0 0-.7.3 3 3 0 0 "
    "0-.9 2.2 5.2 5.2 0 0 0 1.1 2.8 11.9 11.9 0 0 0 4.6 4c1.7.7 2.4.8 3.2.7.5-.1 1.5-.6 1.8-1.2.2-.6.2-1.1.1-1.2z'/></svg>"
)
_ICONO_CHAT = (
    "<img alt='' width='20' height='20' src='data:image/svg+xml;base64,"
    + base64.b64encode(_ICONO_CHAT_SVG.encode()).decode("ascii") + "'>"
)

CSS = f"""
<style>
[data-testid='stMainBlockContainer'] {{
  max-width: 1240px; margin: 0 auto; padding-top: 1.4rem; padding-bottom: 5.5rem;
}}
/* Sin íconos de Streamlit arriba a la derecha (menú, compartir, GitHub, estrella, desplegar).
   No se oculta stHeader completo: ahí vive el botón para volver a abrir la barra lateral. */
[data-testid='stToolbarActions'], [data-testid='stToolbarActionButton'], [data-testid='stMainMenu'],
[data-testid='stAppDeployButton'], [data-testid='stDecoration'] {{ display: none !important; }}
[data-testid='stHeader'] {{ background: transparent; }}
[data-testid='stMetric'] {{ background: #FFFFFF; box-shadow: 0 1px 2px rgba(15,23,42,.05); }}
[data-testid='stMetricLabel'] p {{ font-size: .98rem; color: {GRIS}; font-weight: 500; }}
[data-testid='stBaseButton-primary'], [data-testid='stBaseButton-secondary'] {{ min-height: 2.8rem; font-weight: 600; }}
[data-testid='stTextInputRootElement'] input {{ font-size: 1.02rem; }}
[data-testid='stSidebarNav'] a span {{ font-size: 1.02rem; font-weight: 500; }}
/* Tarjetas de Vender: rejilla que llena la fila (2 por fila en portátil, 3 o más en monitor grande). */
[data-testid='stLayoutWrapper']:has(> [class*='st-key-tarjeta_']) {{
  flex: 1 1 200px !important; min-width: 200px; max-width: 340px;
}}

.sb-cabecera {{
  background: radial-gradient(560px 260px at 100% 0, {AZUL}, transparent 72%),
    linear-gradient(160deg, {TINTA}, var(--sb-medio));
  color: #FFFFFF; border-radius: 18px; padding: 1.15rem 1.5rem; margin: 0 0 1.3rem 0;
  display: flex; align-items: center; justify-content: space-between; gap: 1rem;
  box-shadow: 0 8px 24px rgba(15,23,42,.18);
}}
.sb-cabecera h1 {{ color: #FFFFFF; font-size: 1.95rem; margin: 0; padding: 0; line-height: 1.15; font-weight: 800;
  letter-spacing: -.01em; }}
.sb-cabecera .sb-sub {{ color: var(--sb-sobre-oscuro); font-size: 1rem; margin-top: .3rem; }}
.sb-cabecera .sb-der {{ display: flex; align-items: center; gap: .9rem; }}
.sb-cabecera .sb-chip {{
  border: 1px solid rgba(255,255,255,.35); color: #FFFFFF; background: rgba(255,255,255,.08);
  border-radius: 999px; padding: .3rem .9rem; font-size: .9rem; white-space: nowrap;
}}
.sb-cabecera img {{ height: 46px; width: auto; opacity: .95; }}

.sb-pie {{
  margin-top: 2.6rem; border-top: 1px solid {LINEA}; padding-top: 1.1rem;
  display: flex; flex-direction: column; align-items: center; text-align: center; gap: .7rem;
  color: {GRIS}; font-size: .92rem;
}}
.sb-pie .sb-marca {{ display: flex; align-items: center; justify-content: center; gap: .9rem; text-align: left; }}
.sb-pie img {{ height: 34px; width: auto; }}
.sb-pie b {{ color: {TINTA}; }}
.sb-pie a {{ color: {AZUL}; text-decoration: none; font-weight: 600; }}
.sb-pie .sb-redes {{ display: flex; flex-wrap: wrap; justify-content: center; gap: .4rem 1.1rem; }}

.sb-wa {{
  display: inline-flex; align-items: center; gap: .5rem; background: {VERDE_WA}; color: #FFFFFF !important;
  border-radius: 999px; padding: .55rem 1.05rem; font-weight: 700; text-decoration: none !important;
  box-shadow: 0 6px 18px rgba(37,211,102,.35); font-size: .95rem;
}}
.sb-wa:hover {{ filter: brightness(.95); }}
.sb-flotante {{ position: fixed; right: 22px; bottom: 20px; z-index: 999990; }}

.sb-tarjeta {{
  background: #FFFFFF; border: 1px solid {LINEA}; border-radius: 16px; padding: 1.1rem 1.2rem; height: 100%;
  box-shadow: 0 1px 3px rgba(15,23,42,.05);
}}
.sb-tarjeta h3 {{ margin: 0 0 .15rem 0; font-size: 1.2rem; color: {TINTA}; font-weight: 700; }}
.sb-tarjeta .sb-etq {{ color: {AZUL}; font-weight: 600; font-size: .9rem; text-transform: uppercase;
  letter-spacing: .04em; }}
.sb-tarjeta p {{ color: {GRIS}; margin: .45rem 0; }}
.sb-tarjeta ul {{ margin: .3rem 0 0 0; padding-left: 1.1rem; color: {TINTA}; }}
.sb-tarjeta li {{ margin: .18rem 0; }}
.sb-tarjeta.sb-actual {{ border: 2px solid {AZUL}; background: {AZUL_CLARO}; }}

.sb-hero {{
  background: radial-gradient(620px 420px at 100% 0, {AZUL}, transparent 70%),
    linear-gradient(160deg, {TINTA}, var(--sb-medio)); color: #FFFFFF;
  border-radius: 22px; padding: 2rem 2.1rem; box-shadow: 0 12px 32px rgba(15,23,42,.22);
}}
.sb-hero img.sb-logo {{ height: 54px; width: auto; }}
.sb-hero h1 {{ color: #FFFFFF; font-size: 2.3rem; line-height: 1.1; margin: 1.1rem 0 .4rem 0; font-weight: 800; }}
.sb-hero .sb-acento {{ color: {AZUL_SUAVE}; }}
.sb-hero p {{ color: var(--sb-sobre-oscuro); font-size: 1.05rem; margin: .3rem 0; }}
.sb-hero ul {{ color: #FFFFFF; margin: .9rem 0 0 0; padding-left: 1.2rem; }}
.sb-hero li {{ margin: .25rem 0; }}
.sb-hero .sb-firma {{ margin-top: 1.2rem; color: var(--sb-sobre-oscuro); font-size: .92rem; }}

.sb-clientes {{ display: grid; grid-template-columns: repeat(auto-fill, minmax(170px, 1fr)); gap: .9rem; }}
@media (min-width: 900px) {{ .sb-clientes {{ grid-template-columns: repeat(3, 1fr); }} }}
.sb-cliente {{ background: #FFFFFF; border: 1px solid {LINEA}; border-radius: 14px; padding: .9rem; text-align: center; }}
.sb-cliente img {{ height: 64px; max-width: 100%; object-fit: contain; }}
.sb-cliente b {{ display: block; margin-top: .45rem; color: {TINTA}; }}
.sb-cliente span {{ color: {GRIS}; font-size: .85rem; }}
a.sb-cliente, a.sb-cliente * {{ text-decoration: none !important; }}
a.sb-cliente:hover {{ border-color: {AZUL}; }}

.sb-ceo {{ display: flex; gap: 1.2rem; align-items: center; }}
.sb-ceo .sb-avatar {{
  width: 84px; height: 84px; border-radius: 50%; flex: 0 0 84px; display: flex; align-items: center;
  justify-content: center; background: linear-gradient(135deg, {TINTA}, {AZUL}); color: #FFFFFF;
  font-size: 1.9rem; font-weight: 800;
}}

/* ---- Lanzamiento 0.3: acabado visual (solo interfaz) ---- */
@keyframes sb-entrada {{ from {{ opacity: 0; transform: translateY(6px); }} to {{ opacity: 1; transform: none; }} }}
[data-testid='stMainBlockContainer'] > div {{ animation: sb-entrada .35s ease-out both; }}
[data-testid='stMetric'] {{
  border-radius: 16px; box-shadow: inset 4px 0 0 {AZUL}, 0 1px 2px rgba(15,23,42,.05);
  transition: transform .15s ease, box-shadow .15s ease;
}}
[data-testid='stMetric']:hover {{ transform: translateY(-2px);
  box-shadow: inset 4px 0 0 {AZUL}, 0 10px 24px rgba(15,23,42,.08); }}
[data-testid='stMetricValue'] {{ color: {TINTA}; letter-spacing: -.01em; }}
[data-testid='stHeading'] h2, [data-testid='stHeading'] h3 {{ letter-spacing: -.01em; }}
[data-testid='stPlotlyChart'] {{
  background: #FFFFFF; border: 1px solid {LINEA}; border-radius: 16px; overflow: hidden;
  box-shadow: 0 1px 3px rgba(15,23,42,.05);
}}
[data-testid='stExpander'] details {{ background: #FFFFFF; border-radius: 14px; }}
[data-testid='stForm'] {{ background: #FFFFFF; border-radius: 16px; box-shadow: 0 1px 3px rgba(15,23,42,.05); }}
/* Pestañas como píldoras. */
[data-testid='stTab'] p {{ font-size: .95rem; }}
[data-testid='stTabs'] [role='tablist'] {{ gap: .35rem; flex-wrap: wrap; border-bottom: none; }}
[data-testid='stTab'] {{
  background: #FFFFFF; border: 1px solid {LINEA}; border-radius: 999px; padding: .3rem .85rem !important;
  transition: background .15s ease, border-color .15s ease;
}}
[data-testid='stTab']:hover {{ border-color: {AZUL_SUAVE}; }}
[data-testid='stTab'][aria-selected='true'] {{ background: {AZUL}; border-color: {AZUL}; }}
[data-testid='stTab'][aria-selected='true'] p {{ color: #FFFFFF; font-weight: 600; }}
[data-testid='stTabs'] [data-baseweb='tab-highlight'], [data-testid='stTabs'] [data-baseweb='tab-border'] {{
  display: none;
}}
/* Barra lateral: la pantalla activa lleva la marca azul a la izquierda. */
[data-testid='stSidebarNavLink'][aria-current='page'] {{ box-shadow: inset 3px 0 0 {AZUL_SUAVE}; }}
[data-testid='stSidebarNavLink'] {{ transition: background .15s ease; }}
/* Tarjetas de producto en Vender. */
[class*='st-key-tarjeta_'] {{
  background: #FFFFFF; border-radius: 16px !important; transition: transform .15s ease, box-shadow .15s ease;
}}
[class*='st-key-tarjeta_']:hover {{ transform: translateY(-2px); box-shadow: 0 10px 24px rgba(15,23,42,.12); }}
.sb-precio {{ font-size: 1.35rem; font-weight: 800; color: {TINTA}; letter-spacing: -.01em; }}
/* Acceso. */
.st-key-sb_login {{
  background: #FFFFFF; border-radius: 22px !important; padding: 1.4rem 1.5rem;
  box-shadow: 0 12px 32px rgba(15,23,42,.08);
}}
.sb-sello {{
  display: inline-flex; align-items: center; gap: .4rem; background: {AZUL_CLARO}; color: {AZUL_OSCURO};
  border-radius: 999px; padding: .25rem .8rem; font-size: .85rem; font-weight: 700; letter-spacing: .02em;
}}
.sb-logo-negocio {{ background: #FFFFFF; border-radius: 14px; padding: .7rem; text-align: center; margin-bottom: .3rem; }}
.sb-logo-negocio img {{ max-width: 100%; max-height: 90px; width: auto; }}
.sb-hero li::marker {{ color: {AZUL_SUAVE}; }}
@media (max-width: 640px) {{
  .sb-cabecera {{ padding: .9rem 1.1rem; }}
  .sb-cabecera h1 {{ font-size: 1.5rem; }}
  .sb-hero {{ padding: 1.4rem 1.3rem; }}
  .sb-hero h1 {{ font-size: 1.8rem; }}
  .sb-pie {{ justify-content: center; text-align: center; }}
}}
@media (max-width: 640px) {{
  .sb-cabecera img, .sb-cabecera .sb-chip {{ display: none; }}
  .sb-flotante .sb-texto {{ display: none; }}
}}
</style>
"""


@cache
def imagen_b64(nombre: str) -> str:
    """Data URI de una imagen de `assets/` (para usarla dentro de HTML)."""
    ruta = _RAIZ / nombre
    tipo = "image/png" if ruta.suffix == ".png" else "image/jpeg"
    return f"data:{tipo};base64,{base64.b64encode(ruta.read_bytes()).decode('ascii')}"


# Piezas propias de Streamlit: su color sale de config.toml (azul SAVA), igual para toda la app. Aquí toman el del
# negocio que está abierto, sin tocar la configuración que comparten todos.
_NATIVAS = """<style>
.st-key-sava_cookie { display: none !important; }  /* cookie de la sesión: no ocupa espacio */
[data-testid='stApp'] { background: var(--sb-fondo); }
[data-testid='stSidebar'] { background: var(--sb-tinta); }
[data-testid='stMain'] [data-testid^='stBaseButton-primary'], [role='dialog'] [data-testid^='stBaseButton-primary'] {
  background: var(--sb-primario); border-color: var(--sb-primario); color: #FFFFFF; }
[data-testid='stMain'] [data-testid^='stBaseButton-primary']:hover,
[role='dialog'] [data-testid^='stBaseButton-primary']:hover {
  background: var(--sb-oscuro); border-color: var(--sb-oscuro); }
[data-testid^='stBaseButton-primary']:disabled { opacity: .45; }
[data-testid='stMain'] [data-testid='stBaseButton-secondary']:hover {
  border-color: var(--sb-primario); color: var(--sb-primario); }
[data-testid='stTab'] .react-aria-SelectionIndicator { background: transparent !important; }
[data-testid='stButtonGroup'] button[data-selected='true'] {
  background: var(--sb-claro) !important; border-color: var(--sb-primario) !important; color: var(--sb-oscuro) !important; }
[data-testid='stButtonGroup'] button[data-selected='true'] * { color: var(--sb-oscuro) !important; }
[data-testid='stMain'] [data-testid='stTextInputRootElement'], [data-testid='stMain'] [data-testid='stDateInputField'],
[data-testid='stMain'] [data-testid='stMultiSelect'] [role='group'],
[data-testid='stMain'] [data-testid='stSelectbox'] [role='group'] { background: var(--sb-claro); }
[data-testid='stMultiSelectTagsContainer'] [data-tag] { background: var(--sb-primario); color: #FFFFFF; }
/* Las cifras se leen completas: se achican antes que cortarse con puntos suspensivos. */
[data-testid='stMetricValue'] { font-size: clamp(1.15rem, 1.75vw, 1.85rem); }
[data-testid='stMetricValue'] * { white-space: normal; overflow: visible; }
[data-testid='stMetricLabel'] { height: auto !important; min-height: 0; }
[data-testid='stMetricLabel'] div, [data-testid='stMetricLabel'] p { white-space: normal !important; overflow: visible !important; }
[data-testid='stMain'] input[type='checkbox'], [data-testid='stMain'] input[type='radio'] {
  accent-color: var(--sb-primario); }
[data-testid='stMain'] [data-testid='stMarkdownContainer'] a:not([class]) { color: var(--sb-oscuro); }
/* En el celular el logo del menú cerrado queda arriba: el encabezado baja para no taparse. */
@media (max-width: 768px) { [data-testid='stMainBlockContainer'] { padding-top: 4.2rem; } }
/* Al final de la página, el botón fijo de ayuda queda debajo de la tarjeta de SAVA y no la tapa. */
[data-testid='stMain']:has(.sb-flotante) .svm-pie { margin-bottom: 4.6rem; }
</style>"""


def estilos(paleta: pal.Paleta = pal.SAVA) -> None:
    """Hojas de estilo con los colores del negocio. Va antes de cualquier otra cosa en pantalla."""
    st.html(f"<style>{paleta.css()}</style>" + CSS + _NATIVAS + tarjetas.CSS + marca.CSS)


def encabezado(titulo: str, subtitulo: str = "", etiqueta: str = "") -> None:
    """Franja azul SAVA con el colibrí: título de la pantalla, subtítulo y una etiqueta opcional."""
    sub = f"<div class='sb-sub'>{escape(subtitulo)}</div>" if subtitulo else ""
    chip = f"<div class='sb-chip'>{escape(etiqueta)}</div>" if etiqueta else ""
    cliente = marca_cliente.actual()
    insignia = (marca_cliente.insignia(cliente) if cliente.logo else "") if cliente else (
        f"<img src='{imagen_b64('colibri_blanco.png')}' alt='SAVA'>")
    st.html(
        f"<div class='sb-cabecera'><div><h1>{escape(titulo)}</h1>{sub}</div>"
        f"<div class='sb-der'>{chip}{insignia}</div></div>"
    )


def boton_whatsapp(texto: str, enlace: str, flotante: bool = False) -> None:
    """Botón verde de WhatsApp (se abre en una pestaña nueva)."""
    boton = (f"<a class='sb-wa' href='{escape(enlace)}' target='_blank' rel='noopener noreferrer'>"
             f"{_ICONO_CHAT}<span class='sb-texto'>{escape(texto)}</span></a>")
    st.html(f"<div class='sb-flotante'>{boton}</div>" if flotante else boton)


def soporte_flotante(negocio: str, pantalla: str = "") -> None:
    """Botón fijo abajo a la derecha, en todas las pantallas: «¿Algo falló? Escríbenos»."""
    boton_whatsapp("¿Algo falló? Escríbenos", sava.enlace_soporte(negocio, pantalla), flotante=True)


def pie_sava() -> None:
    """Pie de página de SAVA al final de cada pantalla: logo, nombre, lema, enlace, WhatsApp e Instagram."""
    st.html(marca.bloque_html())


def sello_sidebar(negocio: str) -> None:
    """Bloque de SAVA al final de la barra lateral: logo, lema, enlace, WhatsApp e Instagram."""
    st.html(marca.bloque_html(lateral=True, oscuro=True, mensaje_wa=sava.mensaje_soporte(negocio)))


def tarjeta(titulo: str, etiqueta: str, linea: str, items: tuple[str, ...] | list[str], actual: bool = False) -> str:
    lis = "".join(f"<li>{escape(i)}</li>" for i in items)
    clase = "sb-tarjeta sb-actual" if actual else "sb-tarjeta"
    return (f"<div class='{clase}'><div class='sb-etq'>{escape(etiqueta)}</div><h3>{escape(titulo)}</h3>"
            f"<p>{escape(linea)}</p><ul>{lis}</ul></div>")


def vitrina_stock(negocio: str, contexto: str) -> None:
    """Recuadro discreto con lo que SAVA Stock suma sobre Basic (sin precios: la cotización va por WhatsApp)."""
    extras = sava.ventajas(0, 1)
    with st.expander(f":material/workspace_premium: {contexto}: lo que suma SAVA Stock", expanded=False):
        st.markdown("Su programa es **SAVA Basic**. Cuando el negocio crezca, **SAVA Stock** agrega:")
        mitad = (len(extras) + 1) // 2
        c1, c2 = st.columns(2)
        c1.markdown("\n".join(f"- {x}" for x in extras[:mitad]))
        c2.markdown("\n".join(f"- {x}" for x in extras[mitad:]))
        boton_whatsapp("Quiero conocer SAVA Stock", sava.enlace_whatsapp(
            f"Hola SAVA, uso SAVA Basic en {negocio or 'mi negocio'} y quiero conocer SAVA Stock."))

