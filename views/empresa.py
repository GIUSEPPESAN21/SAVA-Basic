"""SAVA Software: quiénes somos, fundador, planes, servicios, clientes y contacto (solo interfaz)."""
from __future__ import annotations

from html import escape

import streamlit as st

from core import sava
from views.contexto import Ctx
from views.ui import boton_whatsapp, encabezado, imagen_b64, tarjeta


def render(ctx: Ctx) -> None:
    negocio = ctx.cfg.get("negocio.nombre", "")
    encabezado(sava.EMPRESA, f"{sava.LEMA} · {sava.ZONA}", "Hecho en el Valle del Cauca")

    izq, der = st.columns([1.5, 1], gap="large")
    with izq:
        st.html(
            "<div class='sb-hero'>"
            f"<img class='sb-logo' src='{imagen_b64('logo_blanco.png')}' alt='SAVA Software'>"
            f"<h1>Tu negocio, <span class='sb-acento'>bajo control.</span></h1>"
            f"<p>{escape(sava.DESCRIPCION)}</p>"
            f"<div class='sb-firma'>{escape(sava.FIRMA)}</div>"
            "</div>"
        )
    with der:
        with st.container(border=True):
            st.subheader("Soporte y contacto", anchor=False)
            st.markdown("¿Algo falló o tiene una duda? Escríbanos: el mensaje ya va escrito con el nombre del "
                        "programa y de su negocio.")
            boton_whatsapp(f"WhatsApp {sava.TELEFONO}", sava.enlace_soporte(negocio, "SAVA Software"))
            st.markdown(
                f"**Teléfono:** [{sava.TELEFONO}](tel:{sava.TELEFONO_TEL})  \n"
                f"**Correo:** [{sava.CORREO}](mailto:{sava.CORREO})  \n"
                f"**Instagram:** [@{sava.INSTAGRAM_USUARIO}]({sava.INSTAGRAM})  \n"
                f"**Sitio web:** [{sava.WEB.removeprefix('https://')}]({sava.WEB})  \n"
                f"**Dónde estamos:** {sava.SEDE} · atendemos {sava.ZONA}"
            )

    st.subheader("Quién está detrás", anchor=False)
    with st.container(border=True):
        iniciales = "".join(p[0] for p in sava.CEO_NOMBRE.split()[::2])[:2]
        st.html(
            "<div class='sb-ceo'>"
            f"<div class='sb-avatar'>{escape(iniciales)}</div>"
            f"<div><div style='font-size:1.25rem;font-weight:800'>{escape(sava.CEO_NOMBRE)}</div>"
            f"<div style='color:#2563EB;font-weight:600'>{escape(sava.CEO_CARGO)} · {escape(sava.EMPRESA)}</div>"
            f"<div style='color:#475569;margin-top:.35rem'>{escape(sava.CEO_PERFIL)}</div></div>"
            "</div>"
        )
        c1, c2, c3 = st.columns(3)
        c1.link_button("LinkedIn de SAVA", sava.LINKEDIN, icon=":material/work:", width="stretch")
        c2.link_button("YouTube", sava.YOUTUBE, icon=":material/smart_display:", width="stretch")
        c3.link_button("TikTok", sava.TIKTOK, icon=":material/music_note:", width="stretch")

    st.subheader("Planes de SAVA", anchor=False)
    st.caption("Usted está usando **SAVA Basic**. Cuando su negocio crezca, pasa a Stock o a la licencia sin "
               "perder la información. Cotización sin compromiso por WhatsApp.")
    cols = st.columns(len(sava.PLANES))
    for col, plan in zip(cols, sava.PLANES, strict=True):
        with col:
            actual = plan.nombre == sava.PRODUCTO
            st.html(tarjeta(plan.nombre, "Su plan actual" if actual else "Plan", plan.para_quien, plan.incluye,
                            actual=actual))
            st.link_button(f"Cotizar {plan.nombre}", sava.enlace_cotizacion(plan.nombre), width="stretch",
                           icon=":material/request_quote:", type="primary" if not actual else "secondary")

    st.subheader("Servicios", anchor=False)
    cols = st.columns(2)
    for k, s in enumerate(sava.SERVICIOS):
        with cols[k % 2]:
            st.html(tarjeta(s.nombre, s.etiqueta, s.linea, s.incluye))
            st.link_button(f"Preguntar por {s.nombre}", sava.enlace_whatsapp(s.mensaje), width="stretch",
                           icon=":material/chat:")
            st.write("")
    st.caption(sava.NOTA_DIAN)

    st.subheader("Negocios que ya confían en SAVA", anchor=False)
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
