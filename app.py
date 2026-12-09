"""SAVA Basic: inventario y ventas para cualquier negocio. Solo enrutado, sesión y acceso."""
from __future__ import annotations

import streamlit as st

from core import auth, sava
from views import ajustes, caja, empresa, inicio, inventario, reportes, vender, ventas
from views.contexto import es_demo_publica, estado_guardado, hay_nube, obtener_ctx, secreto
from views.ui import boton_whatsapp, estilos, imagen_b64, pie_sava, sello_sidebar, soporte_flotante

st.set_page_config(page_title="SAVA Basic · Inventario y ventas · SAVA Software", page_icon="assets/icono.png",
                   layout="wide")
estilos()


def _login(nombre: str) -> None:
    izq, der = st.columns(2, gap="large", vertical_alignment="center")
    with izq:
        st.html(
            "<div class='sb-hero'>"
            f"<img class='sb-logo' src='{imagen_b64('logo_blanco.png')}' alt='SAVA Software'>"
            "<h1>SAVA Basic<br><span class='sb-acento'>Tu negocio, bajo control.</span></h1>"
            "<p>Inventario y ventas listos para usar, para cualquier comercio.</p>"
            "<ul><li>Venta rápida con lector de código de barras</li>"
            "<li>Alertas antes de que algo se agote y qué pedir</li>"
            "<li>Cuadre de caja y reportes en PDF</li>"
            "<li>Soporte directo por WhatsApp</li></ul>"
            f"<div class='sb-firma'>{sava.EMPRESA} · {sava.LEMA} · {sava.ZONA}</div>"
            "</div>"
        )
    with der, st.container(border=True, key="sb_login"):
        st.html("<span class='sb-sello'>SAVA Basic · Acceso seguro</span>")
        st.subheader(nombre, anchor=False)
        st.caption("Ingrese la clave del negocio para entrar.")
        configurada = secreto("APP_PASSWORD")
        if not configurada and not hay_nube():
            configurada = "demo"
            st.info("Modo demostración sin base en la nube. Clave: **demo**", icon=":material/science:")
        elif es_demo_publica() and configurada:
            st.info(f"**Demo pública de SAVA Basic.** Clave: **{configurada}**  \nPruebe vender, revisar el "
                    "inventario y ver los reportes. Los datos son de ejemplo.", icon=":material/science:")
        if not configurada:
            st.error("Falta APP_PASSWORD en los secrets de Streamlit. Ver DEPLOY.md.")
            boton_whatsapp("Pedir ayuda a SAVA", sava.enlace_soporte(nombre, "Acceso", "Falta la clave del programa"))
            st.stop()
        fallidos = st.session_state.get("intentos_fallidos", 0)
        if auth.bloqueado(fallidos):
            st.error("Demasiados intentos fallidos. Cierre esta pestaña y vuelva a intentarlo más tarde.")
            boton_whatsapp("¿Olvidó la clave? Escríbanos", sava.enlace_soporte(nombre, "Acceso", "Olvidé la clave"))
            st.stop()
        with st.form("login"):
            clave = st.text_input("Clave", type="password")
            if st.form_submit_button("Entrar", type="primary", width="stretch"):
                if auth.clave_valida(clave, configurada):
                    st.session_state["autenticado"] = True
                    st.session_state["intentos_fallidos"] = 0
                    st.rerun()
                st.session_state["intentos_fallidos"] = fallidos + 1
                st.error("Clave incorrecta.")
        st.caption(f"¿Problemas para entrar? Soporte por WhatsApp {sava.TELEFONO}.")
        boton_whatsapp("Soporte por WhatsApp", sava.enlace_soporte(nombre, "Acceso"))
    pie_sava()


def main() -> None:
    ctx = obtener_ctx()
    nombre = ctx.cfg.get("negocio.nombre") or "Mi negocio"
    if not st.session_state.get("autenticado"):
        _login(nombre)
        return

    st.logo("assets/logo_blanco.png", size="large", icon_image="assets/icono.png", link=sava.WEB)
    with st.sidebar:
        ciudad = ctx.cfg.get("negocio.ciudad", "")
        st.markdown(f"**{nombre}**  \n" + (f":gray[{ciudad}]" if ciudad else ""))
        if ctx.es_demo:
            st.warning("Datos de demostración", icon=":material/science:")
        if not ctx.en_la_nube:
            st.caption("Sin base en la nube: los cambios se pierden al reiniciar.")
        estado_guardado(ctx)

    paginas = {
        "Negocio": [
            st.Page(lambda: inicio.render(ctx), title="Hoy", icon=":material/today:", url_path="hoy", default=True),
            st.Page(lambda: vender.render(ctx), title="Vender", icon=":material/point_of_sale:", url_path="vender"),
            st.Page(lambda: inventario.render(ctx), title="Inventario", icon=":material/inventory_2:",
                    url_path="inventario"),
            st.Page(lambda: ventas.render(ctx), title="Ventas", icon=":material/receipt_long:", url_path="ventas"),
            st.Page(lambda: caja.render(ctx), title="Cuadre de caja", icon=":material/payments:", url_path="caja"),
            st.Page(lambda: reportes.render(ctx), title="Reportes", icon=":material/insights:", url_path="reportes"),
            st.Page(lambda: ajustes.render(ctx), title="Ajustes", icon=":material/settings:", url_path="ajustes"),
        ],
        "SAVA Software": [
            st.Page(lambda: empresa.render(ctx), title="Conozca SAVA", icon=":material/rocket_launch:",
                    url_path="sava"),
        ],
    }
    nav = st.navigation(paginas)
    with st.sidebar:
        st.divider()
        sello_sidebar(nombre)
        if st.button("Salir", icon=":material/logout:", width="stretch"):
            st.session_state.clear()
            st.rerun()
    try:
        nav.run()
    except Exception as exc:  # noqa: BLE001 - cualquier falla inesperada: mensaje amable y soporte directo
        st.error("Algo salió mal en esta pantalla. Sus datos están a salvo. Avísenos y lo revisamos.",
                 icon=":material/error:")
        boton_whatsapp("Reportar la falla a SAVA por WhatsApp",
                       sava.enlace_soporte(nombre, nav.title, f"{type(exc).__name__}: {exc}"))
    soporte_flotante(nombre, nav.title)
    pie_sava()


main()
