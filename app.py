"""SAVA Basic: inventario y ventas para cualquier negocio. Solo enrutado, sesión y acceso."""
from __future__ import annotations

from datetime import datetime
from html import escape
from pathlib import Path

import streamlit as st

from core import auth, demo, sava, tenants
from core.storage import BaseNoDisponibleError, Store
from core.timeutil import hora_colombiana, now_utc
from views import (
    ajustes,
    caja,
    empresa,
    inicio,
    inventario,
    marca_cliente,
    negocios,
    portada,
    rendimiento,
    reportes,
    vender,
    ventas,
)
from views.avisos import mostrar as mostrar_avisos
from views.contexto import (
    abre_maestra,
    abrir_sesion,
    anotar_soporte,
    aviso_fin_de_sesion,
    clave_configurada,
    clave_correcta,
    directorio,
    estado_guardado,
    freno_maestra,
    hay_nube,
    logo_de,
    navegador,
    obtener_ctx,
    perfil_negocio,
    portada_sesion,
    salir,
    sesion_abierta,
    slug_solicitado,
)
from views.ui import boton_whatsapp, estilos, pie_sava, sello_sidebar, soporte_flotante

st.set_page_config(page_title="SAVA Basic · Inventario y ventas · SAVA Software", page_icon="assets/icono.png",
                   layout="wide")

_LOGO_SAVA_BLANCO = Path(__file__).resolve().parent / "assets" / "logo_blanco.png"


@st.cache_resource(show_spinner=False)
def _limite(slug: str) -> auth.LimiteIntentos:
    """Un contador por negocio: las claves mal escritas en un negocio no afectan a los demás."""
    return auth.LimiteIntentos()


def _pantalla_espera(nombre: str, hasta: datetime) -> None:
    st.error("Demasiadas claves incorrectas. Por seguridad, espere y vuelva a intentarlo a las "
             f"**{hora_colombiana(hasta).split(' ', 1)[1]}**.", icon=":material/lock:")
    boton_whatsapp("¿Olvidó la clave? Escríbanos", sava.enlace_soporte(nombre, "Acceso", "Olvidé la clave"))
    pie_sava()
    st.stop()


def _login(nombre: str, slug: str, configurada: str, logo: str, store: Store) -> None:
    with portada.portada(_LOGO_SAVA_BLANCO, nombre, pie=False, logo_negocio=logo):
        portada_sesion(slug)  # aviso de por qué se cerró la sesión (si se cerró) y borrar su cookie
        if configurada == "demo" and not hay_nube():  # equipo de desarrollo: sin nube no hay datos que cuidar
            st.info("Modo de prueba sin base en la nube. Clave: **demo**", icon=":material/science:")
        else:
            st.caption("Ingrese la clave para entrar.")
        if not configurada:
            st.error("Falta APP_PASSWORD en los secrets de Streamlit. Ver DEPLOY.md.")
            boton_whatsapp("Pedir ayuda a SAVA", sava.enlace_soporte(nombre, "Acceso", "Falta la clave del programa"))
            st.stop()
        limite, quien = _limite(slug), navegador()
        hasta = limite.bloqueado_hasta(quien, now_utc())
        if hasta is not None:
            _pantalla_espera(nombre, hasta)
        with st.form("login"):
            clave = st.text_input("Clave", type="password")
            if st.form_submit_button("Entrar", type="primary", width="stretch"):
                if limite.bloqueado_hasta(quien, now_utc()) is not None:
                    st.rerun()
                con_maestra = False
                if clave_correcta(clave, configurada) or (con_maestra := abre_maestra(clave)):
                    if con_maestra:
                        anotar_soporte(store, slug or "principal")
                    limite.registrar_exito(quien)
                    abrir_sesion(slug, configurada, soporte=con_maestra)
                    st.rerun()
                limite.registrar_fallo(quien, now_utc())
                freno_maestra().fallo()
                if limite.bloqueado_hasta(quien, now_utc()) is not None:
                    st.rerun()
                st.error("Clave incorrecta.")
        st.caption(f"Al entrar, la sesión queda abierta {auth.SESION_HORAS} horas en este equipo, aunque recargue la "
                   "página. En un equipo compartido, toque «Salir» al terminar.")
    pie_sava()


def _no_encontrado() -> None:
    with portada.portada(_LOGO_SAVA_BLANCO, "SAVA Basic", pie=False):
        st.error("No encontramos ese negocio. Revise el enlace que le dio SAVA.", icon=":material/search_off:")
        boton_whatsapp("Pedir el enlace a SAVA", sava.enlace_soporte("SAVA Basic", "Acceso", "Enlace de negocio"))
    pie_sava()


def _en_pausa(nombre: str) -> None:
    with portada.portada(_LOGO_SAVA_BLANCO, nombre, pie=False):
        st.info("Este programa está en pausa. Sus datos están guardados.", icon=":material/pause_circle:")
        boton_whatsapp("Hablar con SAVA", sava.enlace_soporte(nombre, "Acceso", "Programa en pausa"))
    pie_sava()


def _sin_base(exc: Exception) -> None:
    """La nube no respondió: se dice claro y no se muestra una base vacía o incompleta."""
    with portada.portada(_LOGO_SAVA_BLANCO, "SAVA Basic", pie=False):
        st.error("No se pudo abrir la base de datos. Sus datos están guardados; intente de nuevo en un minuto.",
                 icon=":material/cloud_off:")
        if st.button("Reintentar", type="primary", width="stretch"):
            st.rerun()
        boton_whatsapp("Avisar a SAVA", sava.enlace_soporte("SAVA Basic", "Acceso", f"Base no disponible: {exc}"))
    pie_sava()


def main() -> None:
    slug = slug_solicitado()
    try:
        negocio = directorio().obtener(slug) if slug else None
    except BaseNoDisponibleError as exc:
        estilos()
        _sin_base(exc)
        return
    marca_cliente.fijar(None, "")
    estilos(negocio.paleta if negocio else tenants.paleta_de_perfil(perfil_negocio()))
    if slug and negocio is None:
        _no_encontrado()
        return
    if negocio and not negocio.activo:
        marca_cliente.fijar(negocio, negocio.nombre, logo_de(negocio))
        _en_pausa(negocio.nombre)
        return
    configurada = clave_configurada(negocio)
    try:
        ctx = obtener_ctx(negocio)
    except BaseNoDisponibleError as exc:
        _sin_base(exc)
        return
    nombre = marca_cliente.nombre_visible(negocio, ctx.cfg.get("negocio.nombre", ""), ctx.es_demo)
    logo = logo_de(negocio)
    cliente = marca_cliente.fijar(negocio, nombre, logo)
    if not sesion_abierta(slug, configurada):
        _login(nombre, slug, configurada, logo, ctx.store)
        return
    aviso_fin_de_sesion(ctx)

    if cliente:
        st.logo(marca_cliente.logo_menu(cliente, ctx.paleta.oscuro), size="large")
    else:
        st.logo("assets/logo_blanco.png", size="large", icon_image="assets/icono.png", link=sava.WEB)
    with st.sidebar:
        ciudad = ctx.cfg.get("negocio.ciudad", "")
        if cliente:
            st.html(marca_cliente.menu_html(cliente, ciudad))
        else:
            if logo:
                st.html(f"<div class='sb-logo-negocio'><img src='{escape(logo)}' alt='{escape(nombre)}'></div>")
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
    if cliente:
        del paginas["SAVA Software"]
    nav = st.navigation(paginas)
    with st.sidebar:
        st.divider()
        if not cliente:  # en el programa de un cliente, SAVA va solo en la tarjeta del pie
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
    mostrar_avisos()  # «Cambio guardado» de lo que se guardó en esta recarga o justo antes de recargar


main()
