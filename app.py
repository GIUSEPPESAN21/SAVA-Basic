"""SAVA Basic: inventario y ventas para cualquier negocio. Solo enrutado, sesión y acceso."""
from __future__ import annotations

from datetime import datetime
from pathlib import Path

import streamlit as st

from core import auth, demo, sava
from core.timeutil import hora_colombiana, now_utc
from views import (
    ajustes,
    caja,
    empresa,
    inicio,
    inventario,
    negocios,
    portada,
    rendimiento,
    reportes,
    vender,
    ventas,
)
from views.contexto import (
    clave_configurada,
    clave_correcta,
    directorio,
    estado_guardado,
    hay_nube,
    obtener_ctx,
    salir,
    slug_solicitado,
)
from views.ui import boton_whatsapp, estilos, pie_sava, sello_sidebar, soporte_flotante

st.set_page_config(page_title="SAVA Basic · Inventario y ventas · SAVA Software", page_icon="assets/icono.png",
                   layout="wide")
estilos()

_LOGO_SAVA_BLANCO = Path(__file__).resolve().parent / "assets" / "logo_blanco.png"


@st.cache_resource(show_spinner=False)
def _cerrojo(slug: str) -> auth.Cerrojo:
    """Un contador por negocio: recargar la página o abrir otra pestaña no lo reinicia, y las claves
    mal escritas en un negocio no dejan por fuera a los demás."""
    return auth.Cerrojo()


def _pantalla_bloqueo(nombre: str, hasta: datetime) -> None:
    st.error(f"Por seguridad, el acceso quedó bloqueado {auth.BLOQUEO_MINUTOS} minutos tras "
             f"{auth.MAX_INTENTOS} claves incorrectas. Podrá intentarlo de nuevo a las "
             f"**{hora_colombiana(hasta).split(' ', 1)[1]}**.", icon=":material/lock:")
    boton_whatsapp("¿Olvidó la clave? Escríbanos", sava.enlace_soporte(nombre, "Acceso", "Olvidé la clave"))
    pie_sava()
    st.stop()


def _login(nombre: str, slug: str, publica: bool, configurada: str) -> None:
    with portada.portada(_LOGO_SAVA_BLANCO, nombre, pie=False):
        if configurada == "demo" and not hay_nube():
            st.info("Modo demostración sin base en la nube. Clave: **demo**", icon=":material/science:")
        elif publica and configurada and not configurada.startswith("pbkdf2$"):
            st.info(f"**Demo pública de SAVA Basic.** Clave: **{configurada}**  \nPruebe vender, revisar el "
                    "inventario y ver los reportes. Los datos son de ejemplo.", icon=":material/science:")
        else:
            st.caption("Ingrese la clave del negocio para entrar.")
        if not configurada:
            st.error("Falta APP_PASSWORD en los secrets de Streamlit. Ver DEPLOY.md.")
            boton_whatsapp("Pedir ayuda a SAVA", sava.enlace_soporte(nombre, "Acceso", "Falta la clave del programa"))
            st.stop()
        # Sin bloqueo en la demo pública: la clave está a la vista y un bloqueo solo dejaría a todos por fuera.
        cerrojo = None if publica else _cerrojo(slug)
        hasta = cerrojo.bloqueado_hasta(now_utc()) if cerrojo else None
        if hasta is not None:
            _pantalla_bloqueo(nombre, hasta)
        with st.form("login"):
            clave = st.text_input("Clave", type="password")
            if st.form_submit_button("Entrar", type="primary", width="stretch"):
                if cerrojo and cerrojo.bloqueado_hasta(now_utc()) is not None:
                    st.rerun()  # otra pestaña activó el bloqueo mientras este formulario estaba abierto
                if clave_correcta(clave, configurada):
                    if cerrojo:
                        cerrojo.registrar_exito()
                    st.session_state["autenticado"] = slug or "_"
                    st.rerun()
                if cerrojo and cerrojo.registrar_fallo(now_utc()) is not None:
                    st.rerun()
                st.error("Clave incorrecta.")
    pie_sava()


def _no_encontrado() -> None:
    with portada.portada(_LOGO_SAVA_BLANCO, "SAVA Basic", pie=False):
        st.error("No encontramos ese negocio. Revise el enlace que le dio SAVA.", icon=":material/search_off:")
        boton_whatsapp("Pedir el enlace a SAVA", sava.enlace_soporte("SAVA Basic", "Acceso", "Enlace de negocio"))
    pie_sava()


def main() -> None:
    slug = slug_solicitado()
    negocio = directorio().obtener(slug) if slug else None
    if slug and negocio is None:
        _no_encontrado()
        return
    ctx = obtener_ctx(negocio)
    nombre = ctx.cfg.get("negocio.nombre") or (negocio.nombre if negocio else "Mi negocio")
    if st.session_state.get("autenticado") != (slug or "_"):
        _login(nombre, slug, ctx.demo_publica, clave_configurada(negocio))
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
    if ctx.perfil == demo.PERFIL_PERFUMERIA:
        paginas["Negocio"].insert(3, st.Page(lambda: rendimiento.render(ctx), title="Rendimiento del termo",
                                             icon=":material/water_drop:", url_path="termo"))
    if "admin" in st.query_params:
        st.session_state["ver_admin"] = True
    if negocio is None and (not ctx.demo_publica or st.session_state.get("ver_admin")):
        paginas["SAVA Software"].append(
            st.Page(lambda: negocios.render(ctx), title="Negocios", icon=":material/storefront:", url_path="negocios")
        )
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
