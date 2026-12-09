"""«Conozca SAVA»: la página común de los tres planes, más la vitrina de clientes de Basic (solo interfaz)."""
from __future__ import annotations

from html import escape
from pathlib import Path

import streamlit as st

from core import sava
from views import sava_info
from views.contexto import Ctx
from views.ui import boton_whatsapp, encabezado, imagen_b64

_LOGO_SAVA = Path(__file__).resolve().parent.parent / "assets" / "logo_blanco.png"


def render(ctx: Ctx) -> None:
    negocio = ctx.cfg.get("negocio.nombre", "")
    encabezado(sava.EMPRESA, f"{sava.LEMA} · {sava.ZONA}", "Hecho en el Valle del Cauca")
    sava_info.render(negocio, _LOGO_SAVA)

    st.html("<h2 style='text-align:center;font-size:1.45rem;font-weight:800;margin:2.2rem 0 1rem 0'>"
            "Negocios que ya confían en SAVA</h2>")
    st.html(
        "<div class='sb-clientes'>"
        + "".join(
            f"<a class='sb-cliente' href='{escape(c.instagram)}' target='_blank' rel='noopener noreferrer'>"
            f"<img src='{imagen_b64(c.logo)}' alt='{escape(c.nombre)}'><b>{escape(c.nombre)}</b>"
            f"<span>{escape(c.descripcion)}</span></a>"
            for c in sava.CLIENTES
        )
        + "</div>"
    )

    st.write("")
    with st.container(border=True):
        a, b = st.columns([2, 1], vertical_alignment="center")
        with a:
            st.subheader("Agende su diagnóstico gratis", anchor=False)
            st.markdown("30 minutos para entender su negocio y lo que necesita. Gratis y sin compromiso.")
        with b:
            boton_whatsapp("Quiero mi diagnóstico", sava.enlace_diagnostico())
