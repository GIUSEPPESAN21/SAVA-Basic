"""Conexión con la base y utilidades compartidas por las pantallas (solo interfaz)."""
from __future__ import annotations

import threading
from dataclasses import dataclass

import streamlit as st

from core import auth, demo, sava, schema, tenants
from core import config as cfg_mod
from core.inventario import pedido_sugerido, stock_por_sku, tabla_inventario
from core.money import format_cop
from core.particionado import ArchivosGitHub, BackendParticionado
from core.storage import BaseNoDisponibleError, ConflictoError, GitHubBackend, MemoryBackend, Store
from core.timeutil import hora_colombiana, local_date, now_utc, parse_iso_utc


@dataclass
class Ctx:
    store: Store
    cfg: dict[str, str]
    en_la_nube: bool
    demo_publica: bool = False
    perfil: str = demo.PERFIL_GENERAL
    negocio: tenants.Negocio | None = None  # None = el negocio principal de la app (sin `?n=`)

    @property
    def es_demo(self) -> bool:
        return self.cfg.get("demo.activo") == "si"


def _secreto(nombre: str, defecto: str = "") -> str:
    try:
        return str(st.secrets.get(nombre, defecto) or defecto)
    except (FileNotFoundError, KeyError, st.errors.StreamlitSecretNotFoundError):
        return defecto


def secreto(nombre: str, defecto: str = "") -> str:
    return _secreto(nombre, defecto)


def es_demo_publica() -> bool:
    """`DEMO_PUBLICA = "si"` en los secrets: demo de SAVA para posibles clientes (clave visible, ajustes bloqueados)."""
    return _secreto("DEMO_PUBLICA").strip().lower() in ("si", "sí", "true", "1")


def perfil_negocio() -> str:
    """`PERFIL_NEGOCIO = "perfumeria"` en los secrets: demo de perfumería y pantalla «Rendimiento del termo».
    Sin el secreto, el programa es la plantilla general de Basic."""
    return demo.perfil_de(_secreto("PERFIL_NEGOCIO")).nombre


def hay_nube() -> bool:
    return bool(_secreto("GITHUB_TOKEN") and _secreto("GITHUB_REPO"))


def _backend_de(repo: str, rama: str, ruta: str):
    """Backend de bytes: GitHub si hay nube, memoria si no (la misma pieza guarda libros y registro)."""
    if repo:
        return GitHubBackend(repo, _secreto("GITHUB_TOKEN"), path=ruta, branch=rama)
    return MemoryBackend()


def intervalo_guardado() -> float:
    """Segundos mínimos entre guardados a la nube (`GUARDADO_INTERVALO_S`, 30 por defecto = máx. 120 por hora)."""
    try:
        return max(0.0, float(_secreto("GUARDADO_INTERVALO_S", "30")))
    except ValueError:
        return 30.0


@st.cache_resource(show_spinner="Abriendo la base de datos…")
def _store(repo: str, rama: str, ruta: str, perfil: str, particionado: bool = False) -> Store:
    if repo:
        if particionado:  # negocio de `?n=`: catálogo + un archivo por mes; `ruta` es su carpeta
            backend = BackendParticionado(
                ArchivosGitHub(repo, _secreto("GITHUB_TOKEN"), rama), ruta, legado=f"{ruta}.xlsx"
            )
        else:
            backend = _backend_de(repo, rama, ruta)
        # Las ventas se confirman al instante y la nube se actualiza en segundo plano, con tope por hora.
        s = Store(backend, guardar_en_segundo_plano=True, intervalo_minimo=intervalo_guardado())
        s.cargar()
        return s
    # Sin secrets: modo demo en memoria (nada se guarda al reiniciar).
    s = Store(MemoryBackend())
    demo.cargar_demo(s, perfil=perfil)
    return s


@st.cache_resource(show_spinner=False)
def _directorio(repo: str, rama: str) -> tenants.Directorio:
    return tenants.Directorio(_backend_de(repo, rama, tenants.RUTA_REGISTRO))


def directorio() -> tenants.Directorio:
    nube = hay_nube()
    return _directorio(_secreto("GITHUB_REPO") if nube else "", _secreto("GITHUB_BRANCH", "main"))


def slug_solicitado() -> str:
    """Valor de `?n=` en la dirección (vacío = el negocio principal de la app)."""
    pedido = str(st.query_params.get("n", "")).strip().lower()
    if pedido:  # Streamlit borra los parámetros al cambiar de página: el negocio se recuerda en la sesión
        st.session_state["_negocio_slug"] = pedido
    return st.session_state.get("_negocio_slug", "")


def store_de(negocio: tenants.Negocio | None) -> Store:
    """Base de un negocio: carpeta `negocios/<slug>/`, o el archivo principal de la app si no hay `?n=`."""
    nube = hay_nube()
    ruta = negocio.carpeta if negocio else _secreto("GITHUB_DB_PATH", "SAVA_BASIC_DB.xlsx")
    perfil = negocio.perfil if negocio else perfil_negocio()
    return _store(
        _secreto("GITHUB_REPO") if nube else "", _secreto("GITHUB_BRANCH", "main"), ruta, perfil, negocio is not None
    )


def clave_configurada(negocio: tenants.Negocio | None) -> str:
    """Clave (o hash) con la que se entra: la propia del negocio o la compartida APP_PASSWORD."""
    if negocio and negocio.clave_hash:
        return negocio.clave_hash
    clave = _secreto("APP_PASSWORD")
    return clave or ("" if hay_nube() else "demo")


def clave_correcta(ingresada: str, configurada: str) -> bool:
    if configurada.startswith("pbkdf2$"):
        return tenants.verificar(ingresada, configurada)
    return auth.clave_valida(ingresada, configurada)


def obtener_ctx(negocio: tenants.Negocio | None = None) -> Ctx:
    publica = negocio.es_demo if negocio else es_demo_publica()
    perfil = negocio.perfil if negocio else perfil_negocio()
    store = store_de(negocio)
    cfg = cfg_mod.leer(store)
    if publica:
        cfg = _mantener_demo(store, cfg, perfil)
    return Ctx(store=store, cfg=cfg, en_la_nube=hay_nube(), demo_publica=publica, perfil=perfil, negocio=negocio)


_LOCK_DEMO = threading.Lock()


def _mantener_demo(store: Store, cfg: dict[str, str], perfil: str) -> dict[str, str]:
    """Demo pública: si la base está vacía o la demo es de otro día, se regenera (una sola vez)."""
    hoy = local_date(now_utc())
    if not (store.tabla(schema.PRODUCTOS).empty or demo.necesita_renovar(cfg, hoy)):
        return cfg
    with _LOCK_DEMO:
        cfg = cfg_mod.leer(store)
        if store.tabla(schema.PRODUCTOS).empty or demo.necesita_renovar(cfg, hoy):
            try:
                with st.spinner("Preparando la demostración de hoy…"):
                    demo.cargar_demo(store, perfil=perfil)
            except (ConflictoError, BaseNoDisponibleError):
                return cfg
        return cfg_mod.leer(store)


def recargar_base(ctx: Ctx) -> None:
    ctx.store.cargar()


def ejecutar(accion, exito: str | None = None):
    """Corre una operación de `core/` y muestra errores amables. Devuelve el resultado o None."""
    try:
        with st.spinner("Guardando…"):
            r = accion()
    except ConflictoError:
        st.error("Otra persona guardó un cambio al mismo tiempo. Ya actualicé los datos: repita la operación.")
        return None
    except BaseNoDisponibleError as exc:
        st.error(f"No se pudo guardar en la nube. Revise la conexión a internet. Detalle: {exc}")
        st.link_button("Avisar a SAVA por WhatsApp", sava.enlace_soporte(detalle=f"Error al guardar: {exc}"),
                       icon=":material/support_agent:")
        return None
    except ValueError as exc:
        st.error(str(exc))
        return None
    if exito:
        st.toast(exito)
    return r


def cop(v: int) -> str:
    return format_cop(int(v))


def con_pesos(df, *columnas: str):
    """Copia para mostrar con los pesos en formato colombiano ($ 1.250.000)."""
    out = df.copy()
    for c in columnas:
        if c in out.columns:
            out[c] = out[c].map(lambda v, c=c: "—" if c == "precio_paquete" and int(v) == 0 else format_cop(int(v)))
    return out


def productos_activos(ctx: Ctx):
    return ctx.store.memo("activos", lambda: ctx.store.tabla(schema.PRODUCTOS).query("activo == 1"))


def stock(ctx: Ctx) -> dict[str, int]:
    return ctx.store.memo("stock", lambda: stock_por_sku(ctx.store.tabla(schema.MOVIMIENTOS)))


def inventario(ctx: Ctx):
    return ctx.store.memo(
        "inventario",
        lambda: tabla_inventario(ctx.store.tabla(schema.PRODUCTOS), ctx.store.tabla(schema.MOVIMIENTOS)),
    )


def pedido(ctx: Ctx):
    hoy = local_date(now_utc()).isoformat()
    return ctx.store.memo(
        f"pedido_{hoy}",
        lambda: pedido_sugerido(ctx.store.tabla(schema.PRODUCTOS), ctx.store.tabla(schema.MOVIMIENTOS)),
    )


def estado_guardado(ctx: Ctx) -> None:
    """Indicador en la barra lateral: guardado, guardando o con problema."""
    if ctx.en_la_nube:
        _indicador(ctx.store)


@st.fragment(run_every=4)
def _indicador(store: Store) -> None:
    e = store.estado_sync()
    if e.en_conflicto:
        st.error("La base cambió fuera del programa. Vaya a Ajustes.", icon=":material/sync_problem:")
    elif e.error:
        st.warning("Sin conexión: los cambios se guardan cuando vuelva internet.", icon=":material/cloud_off:")
    elif e.pendiente:
        st.caption(":material/cloud_upload: Guardando en la nube…")
    else:
        hora = ""
        if e.ultimo_guardado_utc:
            hora = " · " + hora_colombiana(parse_iso_utc(e.ultimo_guardado_utc)).split(" ", 1)[1]
        st.caption(f":material/cloud_done: Todo guardado en la nube{hora}")


def salir(ctx: Ctx) -> None:
    """Cierra la sesión sin perder nada: si hay cambios en camino a la nube, espera a que lleguen."""
    if ctx.en_la_nube and ctx.store.estado_sync().pendiente:
        with st.spinner("Terminando de guardar en la nube antes de salir…"):
            listo = ctx.store.esperar_guardado(timeout=20)
        if not listo and not st.session_state.get("salir_sin_esperar"):
            st.session_state["salir_sin_esperar"] = True
            st.warning("Todavía hay cambios subiendo a la nube. Espere un momento y toque «Salir» otra vez. "
                       "Los cambios no se pierden: el programa los sigue subiendo solo.", icon=":material/cloud_upload:")
            return
    slug = st.session_state.get("_negocio_slug", "")
    st.session_state.clear()
    if slug:
        st.session_state["_negocio_slug"] = slug  # volver a la pantalla de acceso del mismo negocio
    st.rerun()
