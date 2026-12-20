"""Rendimiento del termo: cuántos frascos salen de cada termo de esencia y cuánto dejan (solo interfaz)."""
from __future__ import annotations

import streamlit as st

from core import rendimiento as rend
from core import schema
from core.inventario import etiqueta, registrar_entrada
from core.money import DineroInvalidoError, format_percent, parse_pesos
from core.textos import limpiar
from views.contexto import Ctx, cop, ejecutar
from views.ui import encabezado

# Valores de ejemplo de la demo: 440 ml rinden 5 frascos de 88 ml o 10 de 44 ml.
_EJEMPLO = [
    ("Frasco 88 ml", 88, 95000, 4500),
    ("Frasco 44 ml", 44, 55000, 3200),
    ("Otra presentación (opcional)", 0, 0, 0),
]
_MEZCLA_DEFECTO = [2, 6, 0]


def render(ctx: Ctx) -> None:
    encabezado("Rendimiento del termo", "Cuántos frascos salen de cada termo de esencia y cuánto dejan")
    _pantalla(ctx)


def _pesos(texto: str, nombre: str) -> int | None:
    try:
        return parse_pesos(texto or "0")
    except DineroInvalidoError:
        st.error(f"{nombre}: escriba pesos sin decimales.")
        return None


def _presentaciones() -> list[rend.Presentacion] | None:
    """Lee las tres filas de presentaciones. Las de 0 ml se ignoran."""
    st.markdown("**Presentaciones que vende**")
    filas: list[rend.Presentacion] = []
    for i, (nombre, ml, precio, envase) in enumerate(_EJEMPLO):
        c1, c2, c3, c4 = st.columns([2, 1, 1.3, 1.3])
        n = c1.text_input("Nombre", value=nombre, key=f"pres_nombre_{i}", max_chars=rend.NOMBRE_MAXIMO)
        m = c2.number_input("ml por frasco", min_value=0, max_value=rend.ML_MAXIMO, value=ml, step=1, key=f"pres_ml_{i}")
        pv = _pesos(c3.text_input("Precio de venta", value=str(precio), key=f"pres_precio_{i}"), "Precio de venta")
        env = _pesos(c4.text_input("Envase y etiqueta", value=str(envase), key=f"pres_envase_{i}"), "Envase")
        if pv is None or env is None:
            return None
        if int(m) > 0:
            try:
                filas.append(rend.Presentacion(limpiar(n, rend.NOMBRE_MAXIMO), int(m), pv, env))
            except rend.RendimientoError as exc:
                st.error(str(exc))
                return None
    if not filas:
        st.info("Escriba los ml de al menos una presentación.")
        return None
    return filas


@st.fragment
def _pantalla(ctx: Ctx) -> None:
    st.caption("Escriba cuánto trae el termo y cuánto cuesta. El programa dice cuántos frascos salen de cada tamaño, "
               "cuánto cuesta cada frasco y cuánta utilidad deja.")
    c1, c2, c3 = st.columns([1, 1.3, 1])
    ml_termo = int(c1.number_input("ml del termo", min_value=1, max_value=rend.ML_MAXIMO, value=rend.ML_TERMO_DEFECTO,
                                   step=10, key="termo_ml"))
    costo = _pesos(c2.text_input("Costo del termo de esencia", value="220000", key="termo_costo"), "Costo del termo")
    merma = int(c3.number_input("Merma %", min_value=0, max_value=rend.MERMA_MAXIMA_PCT, value=0, step=1,
                                key="termo_merma", help="Lo que queda pegado en el termo o se derrama al llenar."))
    pres = _presentaciones()
    if costo is None or pres is None:
        return

    try:
        solos = rend.rendimiento_por_presentacion(ml_termo, costo, pres, merma)
    except rend.RendimientoError as exc:
        st.error(str(exc))
        return

    resumen = " o ".join(f"**{r.lineas[0].frascos} frascos** de {r.lineas[0].presentacion.ml} ml" for r in solos)
    st.success(f"Un termo de **{ml_termo} ml** rinde {resumen}.", icon=":material/water_drop:")
    if merma:
        st.caption(f"Con {merma} % de merma se pierden {solos[0].merma_ml} ml y quedan {solos[0].ml_utiles} ml por repartir.")

    cols = st.columns(len(solos))
    for col, r in zip(cols, solos, strict=True):
        ln = r.lineas[0]
        with col:
            st.markdown(f"#### {ln.presentacion.nombre}")
            if ln.frascos == 0:
                st.warning("El termo no alcanza para un frasco de este tamaño.")
                continue
            st.metric("Frascos que salen", ln.frascos, border=True)
            st.metric("Costo por frasco", cop(ln.costo_frasco), help="Esencia + envase y etiqueta.", border=True)
            if ln.presentacion.precio_venta:
                st.metric("Utilidad por frasco", cop(ln.utilidad_frasco),
                          delta=f"{format_percent(ln.utilidad_frasco, ln.presentacion.precio_venta)} del precio", border=True)
                st.metric("Utilidad del termo", cop(ln.utilidad), border=True)
            if r.ml_sobrante:
                st.caption(f"Sobran {r.ml_sobrante} ml.")

    st.divider()
    _mezcla(ctx, ml_termo, costo, pres, merma)


def _mezcla(ctx: Ctx, ml_termo: int, costo: int, pres: list[rend.Presentacion], merma: int) -> None:
    st.markdown("### Mezclar tamaños en un mismo termo")
    st.caption("Por ejemplo: 2 frascos grandes y el resto en pequeños. Le muestra si alcanza y cuánto sobra.")
    cols = st.columns(len(pres))
    cantidades: list[tuple[rend.Presentacion, int]] = []
    for i, (col, p) in enumerate(zip(cols, pres, strict=True)):
        defecto = _MEZCLA_DEFECTO[i] if i < len(_MEZCLA_DEFECTO) else 0
        n = col.number_input(f"Frascos de {p.nombre}", min_value=0, max_value=10000, value=defecto, step=1,
                             key=f"mezcla_{i}")
        cantidades.append((p, int(n)))
    try:
        res = rend.analizar(ml_termo, costo, cantidades, merma)
    except rend.RendimientoError as exc:
        st.error(str(exc))
        return
    m1, m2, m3 = st.columns(3)
    m1.metric("ml usados", f"{res.ml_usados} de {res.ml_utiles}", border=True)
    m2.metric("Ingreso si se vende todo", cop(res.ingreso), border=True)
    m3.metric("Utilidad", cop(res.utilidad), border=True)
    if not res.alcanza:
        st.error(f"No alcanza: faltan {-res.ml_sobrante} ml. Baje la cantidad de algún tamaño.", icon=":material/error:")
        return
    if res.ml_sobrante:
        st.caption(f"Sobran {res.ml_sobrante} ml.")
    elif res.ml_usados:
        st.caption("No sobra nada: el termo queda aprovechado al 100 %.")
    _registrar(ctx, res)


def _registrar(ctx: Ctx, res: rend.Resultado) -> None:
    lineas = [ln for ln in res.lineas if ln.frascos > 0]
    if not lineas:
        return
    st.markdown("### Pasar los frascos al inventario")
    st.caption("Elija a qué producto del inventario entran. El costo por frasco se guarda como costo de la entrada.")
    productos = ctx.store.tabla(schema.PRODUCTOS)
    productos = productos[productos["activo"] == 1]
    opciones = {f"{etiqueta(r['nombre'], r['presentacion'])} ({r['sku']})": r["sku"] for _, r in productos.iterrows()}
    for i, ln in enumerate(lineas):
        c1, c2 = st.columns([2.4, 1])
        elegido = c1.selectbox(f"Producto para «{ln.presentacion.nombre}»", list(opciones), index=None,
                               placeholder="Escriba para buscar…", key=f"reg_prod_{i}")
        if c2.button(f"Registrar {ln.frascos} frascos", key=f"reg_btn_{i}", disabled=not elegido, width="stretch"):
            sku = opciones[elegido]
            nota = f"Termo de {res.ml_termo} ml ({ln.presentacion.ml} ml)"
            if ejecutar(lambda s=sku, ln=ln, nota=nota: registrar_entrada(ctx.store, s, ln.frascos, ln.costo_frasco, nota) or True,
                        f"Entraron {ln.frascos} frascos"):
                st.rerun()
