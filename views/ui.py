"""Piezas visuales compartidas (solo interfaz, sin lógica de negocio).

Todo es HTML/CSS estático y liviano: no agrega cálculos ni recargas.
Solo se usan selectores `data-testid` estables de Streamlit.
"""
from __future__ import annotations

from html import escape
from pathlib import Path

import streamlit as st

# Colores de SAVA Software. SAVA Basic usa siempre esta identidad: la marca
# propia del negocio (colores, logo) es parte de SAVA Stock.
AZUL = "#1E3660"
CELESTE = "#7FB3F5"
AZUL_OSCURO = "#14243F"

# Contenido centrado con ancho máximo cómodo de leer, y un poco menos de
# espacio vacío arriba. Botones y campos un poco más altos para tocar fácil.
CSS = f"""
<style>
[data-testid='stMainBlockContainer'] {{
  max-width: 1240px; margin: 0 auto; padding-top: 1.6rem; padding-bottom: 3rem;
}}
/* Sin íconos de Streamlit arriba a la derecha (menú, compartir, GitHub, estrella, desplegar).
   No se oculta stHeader completo: ahí vive el botón para volver a abrir la barra lateral. */
[data-testid='stToolbarActions'], [data-testid='stToolbarActionButton'], [data-testid='stMainMenu'],
[data-testid='stAppDeployButton'], [data-testid='stDecoration'] {{ display: none !important; }}
[data-testid='stHeader'] {{ background: transparent; }}
[data-testid='stMetric'] {{ background: #FFFFFF; }}
[data-testid='stMetricLabel'] p {{ font-size: 1rem; color: #4A4A4A; }}
[data-testid='stBaseButton-primary'], [data-testid='stBaseButton-secondary'] {{ min-height: 2.9rem; }}
[data-testid='stTextInputRootElement'] input {{ font-size: 1.05rem; }}
[data-testid='stSidebarNav'] a span {{ font-size: 1.05rem; }}
/* Tarjetas de Vender: rejilla que llena la fila (2 por fila en portátil, 3 o más en monitor grande). */
[data-testid='stLayoutWrapper']:has(> [class*='st-key-tarjeta_']) {{
  flex: 1 1 200px !important; min-width: 200px; max-width: 340px;
}}
.sb-cabecera {{
  background: {AZUL}; color: #EAF2FF; border-radius: 16px; padding: 1.1rem 1.5rem;
  margin: 0 0 1.2rem 0; display: flex; align-items: center; justify-content: space-between; gap: 1rem;
  border-bottom: 4px solid {CELESTE};
}}
.sb-cabecera h1 {{ color: #FFFFFF; font-size: 2rem; margin: 0; padding: 0; line-height: 1.15; }}
.sb-cabecera .sb-sub {{ color: {CELESTE}; font-size: 1rem; margin-top: .25rem; }}
.sb-cabecera .sb-chip {{
  border: 1px solid {CELESTE}; color: {CELESTE}; border-radius: 999px; padding: .3rem .9rem;
  font-size: .95rem; white-space: nowrap;
}}
</style>
"""


def estilos() -> None:
    st.html(CSS)


def encabezado(titulo: str, subtitulo: str = "", etiqueta: str = "") -> None:
    """Franja azul SAVA: título de la pantalla, subtítulo y una etiqueta opcional."""
    sub = f"<div class='sb-sub'>{escape(subtitulo)}</div>" if subtitulo else ""
    chip = f"<div class='sb-chip'>{escape(etiqueta)}</div>" if etiqueta else ""
    st.html(f"<div class='sb-cabecera'><div><h1>{escape(titulo)}</h1>{sub}</div>{chip}</div>")


SAVA = {
    "lema": "Software + IA para pymes",
    "zona": "Buga · Tuluá · Cali",
    "whatsapp": "573222074527",
    "whatsapp_txt": "322 207 4527",
    "instagram": "savasoftware",
    "web": "https://savasoftware.streamlit.app",
}
_RAIZ = Path(__file__).resolve().parent.parent / "assets"


def sello_sava(fondo_oscuro: bool = True, con_logo: bool = True) -> None:
    """Sello pequeño de SAVA (logo + datos de contacto) para la barra lateral y Ajustes."""
    if con_logo:
        logo = _RAIZ / ("sava-claro.png" if fondo_oscuro else "sava-oscuro.png")
        st.image(str(logo), width=96)
    st.caption(
        f"**SAVA Basic** · desarrollado por **SAVA Software** · {SAVA['lema']} · {SAVA['zona']}  \n"
        f"[WhatsApp {SAVA['whatsapp_txt']}](https://wa.me/{SAVA['whatsapp']}) · "
        f"[@{SAVA['instagram']}](https://instagram.com/{SAVA['instagram']}) · "
        f"[savasoftware.streamlit.app]({SAVA['web']})"
    )
