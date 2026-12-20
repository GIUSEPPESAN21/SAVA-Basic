"""Negocios: crea y administra los negocios que comparten esta app (solo para SAVA, con clave maestra)."""
from __future__ import annotations

from urllib.parse import urlsplit

import streamlit as st

from core import auth, config, demo, tenants
from core.timeutil import now_utc
from views.contexto import Ctx, clave_correcta, directorio, ejecutar, secreto, store_de
from views.ui import encabezado

_PERFILES = {demo.PERFIL_GENERAL: "Tienda general (miscelánea)", demo.PERFIL_PERFUMERIA: "Perfumería"}
_NUEVA = "negocio_nueva_clave"


@st.cache_resource(show_spinner=False)
def _cerrojo_maestro() -> auth.Cerrojo:
    return auth.Cerrojo()


def _base_url() -> str:
    try:
        partes = urlsplit(str(st.context.url))
        return f"{partes.scheme}://{partes.netloc}"  # sin la ruta de la página (/negocios)
    except Exception:  # noqa: BLE001 - sin URL (pruebas o servidor viejo): se muestra solo el parámetro
        return ""


def enlace(slug: str) -> str:
    return f"{_base_url()}/?n={slug}"


def render(ctx: Ctx) -> None:
    encabezado("Negocios", "Un enlace y una clave para cada negocio", "Solo SAVA")
    maestra = secreto("MASTER_PASSWORD")
    if not maestra:
        st.warning("Falta `MASTER_PASSWORD` en los secrets de Streamlit. Agréguela para poder crear negocios "
                   "(ver DEPLOY.md).", icon=":material/key_off:")
        return
    if not st.session_state.get("master_ok"):
        _acceso(maestra)
        return
    _demos()
    _nuevos()
    _lista()
    _nuevo_formulario()


def _acceso(maestra: str) -> None:
    cerrojo = _cerrojo_maestro()
    hasta = cerrojo.bloqueado_hasta(now_utc())
    if hasta is not None:
        st.error("Demasiados intentos. Espere unos minutos.", icon=":material/lock:")
        return
    with st.form("acceso_maestro"):
        clave = st.text_input("Clave maestra de SAVA", type="password")
        if st.form_submit_button("Entrar", type="primary"):
            if clave_correcta(clave, maestra):
                cerrojo.registrar_exito()
                st.session_state["master_ok"] = True
                st.rerun()
            cerrojo.registrar_fallo(now_utc())
            st.error("Clave incorrecta.")


def _demos() -> None:
    st.subheader("Demos listos", anchor=False)
    st.caption("Ya existen, no hay que crearlos. Entran con la clave de la app (`APP_PASSWORD`).")
    for n in tenants.DEMOS.values():
        st.markdown(f"**{n.nombre}** · {_PERFILES[n.perfil]}  \n`{enlace(n.slug)}`")


def _nuevos() -> None:
    nueva = st.session_state.get(_NUEVA)
    if not nueva:
        return
    with st.container(border=True):
        st.success(f"Listo: **{nueva['nombre']}**", icon=":material/check_circle:")
        st.markdown(f"Enlace: `{enlace(nueva['slug'])}`")
        st.markdown(f"Clave: `{nueva['clave']}`")
        st.caption("La clave se muestra solo ahora: en el registro queda cifrada. Cópiela y entréguela al negocio.")
        if st.button("Ya la copié", key="copiada"):
            del st.session_state[_NUEVA]
            st.rerun()


def _lista() -> None:
    negocios = directorio().listar()
    st.subheader("Negocios creados", anchor=False)
    if not negocios:
        st.caption("Todavía no hay negocios creados.")
        return
    if len(negocios) >= tenants.MAX_RECOMENDADO:
        st.warning(f"Basic recomienda hasta {tenants.MAX_RECOMENDADO} negocios por repositorio de datos. "
                   "Para otro negocio, use un repositorio y una app aparte.", icon=":material/dns:")
    for n in negocios:
        with st.expander(f"{n.nombre} · {_PERFILES.get(n.perfil, n.perfil)}"):
            st.markdown(f"Enlace: `{enlace(n.slug)}`  \nArchivo de datos: `{n.ruta}`")
            with st.form(f"clave_{n.slug}"):
                propia = st.text_input("Clave nueva (vacío = generar una)", type="password", key=f"k_{n.slug}")
                if st.form_submit_button("Cambiar la clave"):
                    clave = ejecutar(lambda s=n.slug, p=propia: directorio().nueva_clave(s, p or None))
                    if clave:
                        st.session_state[_NUEVA] = {"nombre": n.nombre, "slug": n.slug, "clave": clave}
                        st.rerun()


def _nuevo_formulario() -> None:
    st.subheader("Nuevo negocio", anchor=False)
    with st.form("nuevo_negocio", clear_on_submit=False):
        nombre = st.text_input("Nombre del negocio", max_chars=60)
        slug = st.text_input("Enlace (opcional)", help="Si lo deja vacío se arma con el nombre: perfumeria-ana.")
        perfil = st.selectbox("Tipo de negocio", list(_PERFILES), format_func=_PERFILES.get)
        clave = st.text_input(f"Clave (opcional, mínimo {tenants.CLAVE_MIN} caracteres)", type="password",
                              help="Si la deja vacía, SAVA genera una.")
        con_demo = st.checkbox("Cargar datos de ejemplo", help="Catálogo y ventas ficticias, para mostrar el programa.")
        if st.form_submit_button("Crear negocio", type="primary"):
            hecho = ejecutar(lambda: _crear(nombre, slug, perfil, clave, con_demo))
            if hecho:
                st.session_state[_NUEVA] = hecho
                st.rerun()


def _crear(nombre: str, slug: str, perfil: str, clave: str, con_demo: bool) -> dict[str, str]:
    negocio, clave_final = directorio().crear(nombre, slug, perfil, clave or None)
    store = store_de(negocio)
    config.guardar(store, {"negocio.nombre": negocio.nombre})
    if con_demo:
        demo.cargar_demo(store, perfil=perfil)
    return {"nombre": negocio.nombre, "slug": negocio.slug, "clave": clave_final}
