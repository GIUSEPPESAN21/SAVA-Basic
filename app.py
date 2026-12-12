"""SAVA Basic: inventario y ventas para cualquier negocio. Solo enrutado, sesión y acceso."""
from __future__ import annotations

from pathlib import Path

import streamlit as st

from core import auth, sava
from views import ajustes, caja, empresa, inicio, inventario, portada, reportes, vender, ventas
from views.contexto import es_demo_publica, estado_guardado, hay_nube, obtener_ctx, salir, secreto
from views.ui import boton_whatsapp, estilos, pie_sava, sello_sidebar, soporte_flotante

st.set_page_config(page_title="SAVA Basic · Inventario y ventas · SAVA Software", page_icon="assets/icono.png",
                   layout="wide")
estilos()

_LOGO_SAVA_BLANCO = Path(__file__).resolve().parent / "assets" / "logo_blanco.png"


def _login(nombre: str) -> None:
    with portada.portada(_LOGO_SAVA_BLANCO, nombre, pie=False):
        configurada = secreto("APP_PASSWORD")
        if not configurada and not hay_nube():
            configurada = "demo"
            st.info("Modo demostración sin base en la nube. Clave: **demo**", icon=":material/science:")
        elif es_demo_publica() and configurada:
            st.info(f"**Demo pública de SAVA Basic.** Clave: **{configurada}**  \nPruebe vender, revisar el "
                    "inventario y ver los reportes. Los datos son de ejemplo.", icon=":material/science:")
        else:
            st.caption("Ingrese la clave del negocio para entrar.")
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
        st.badge("Plan SAVA Basic", icon=":material/verified:", color="blue")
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
            salir(ctx)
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
