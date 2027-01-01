"""Datos del negocio, base de datos, respaldo y modo demostración."""
from __future__ import annotations

import streamlit as st

from core import config, demo, sava, schema
from core.timeutil import BOGOTA, now_utc
from views import marca_cliente
from views.contexto import Ctx, ejecutar
from views.ui import boton_whatsapp, encabezado, imagen_b64


def render(ctx: Ctx) -> None:
    encabezado("Ajustes", "Datos del negocio, respaldo y demostración")

    if ctx.demo_publica:
        st.info("Esta es la **demo pública** de SAVA Basic: los datos del negocio y el borrado están bloqueados. "
                "La demostración se renueva sola cada día.", icon=":material/lock:")
    else:
        st.subheader("Datos del negocio", anchor=False)
        st.caption("Estos datos salen en el encabezado del programa, en el recibo y en el informe PDF.")
        with st.form("negocio"):
            valores = {}
            c1, c2 = st.columns(2)
            for k, (clave, etiqueta) in enumerate(config.ETIQUETAS.items()):
                valores[clave] = (c1 if k % 2 == 0 else c2).text_input(etiqueta, value=ctx.cfg.get(clave, ""))
            valores["caja.base_inicial"] = st.text_input("Base de caja habitual (pesos)",
                                                         value=ctx.cfg.get("caja.base_inicial", "0"))
            if st.form_submit_button("Guardar", type="primary"):
                if ejecutar(lambda: config.guardar(ctx.store, valores) or True, "Datos guardados"):
                    st.rerun()

    st.subheader("Base de datos y respaldo", anchor=False)
    st.markdown(f"Base: **{ctx.store.backend.descripcion()}**")
    estado = ctx.store.estado_sync()
    if estado.en_conflicto:
        st.error("El archivo de la base cambió en la nube por fuera del programa (alguien lo editó a mano). "
                 "Los cambios hechos aquí NO se han publicado. Descargue el respaldo y elija qué hacer.")
        if st.button("Publicar la versión del programa encima de la de la nube", type="primary"):
            if ejecutar(lambda: ctx.store.forzar_mi_version() or True, "Versión publicada"):
                st.rerun()
    elif estado.error:
        st.warning(estado.error)
    if ctx.store.sha:
        st.caption(f"Versión {ctx.store.sha[:7]}")
    c1, c2 = st.columns(2)
    c1.download_button(
        "Descargar respaldo completo (Excel)",
        ctx.store.exportar,
        f"respaldo_sava_basic_{now_utc().astimezone(BOGOTA):%Y%m%d_%H%M}.xlsx",
        icon=":material/backup:",
        width="stretch",
    )
    if c2.button("Volver a leer la base", icon=":material/sync:", width="stretch",
                 disabled=estado.pendiente, help="Disponible cuando todo esté guardado en la nube."):
        ctx.store.cargar()
        st.rerun()

    st.subheader("Demostración", anchor=False)
    if ctx.es_demo:
        st.info("La base tiene datos de demostración: catálogo genérico, precios de ejemplo y 30 días de ventas "
                "simuladas.")
    with st.expander("Opciones de demostración"):
        if tiene_datos_reales(ctx):
            st.info("Este negocio ya tiene ventas reales: los datos de demostración no se pueden cargar encima.",
                    icon=":material/shield:")
        else:
            st.markdown("**Cargar datos de demostración** reemplaza TODA la base con un catálogo de ejemplo y "
                        "ventas simuladas.")
            ok_demo = st.checkbox("Entiendo que se reemplaza toda la base", key="ok_demo")
            if st.button("Cargar datos de demostración", disabled=not ok_demo):
                if ejecutar(lambda: demo.cargar_demo(ctx.store, perfil=ctx.perfil) or True, "Demostración cargada"):
                    st.rerun()
        if not ctx.demo_publica:
            _empezar_en_limpio(ctx)

    st.subheader("Acerca del programa", anchor=False)
    with st.container(border=True):
        cliente = marca_cliente.actual()  # en el programa de un cliente, el logo de SAVA va solo en la tarjeta del pie
        izq, der = (None, st.container()) if cliente else st.columns([1, 2.2], vertical_alignment="center")
        if izq:
            izq.html(f"<img src='{imagen_b64('logo_oscuro.png')}' alt='SAVA Software' style='width:100%;max-width:220px'>")
        der.markdown(
            f"**{sava.PRODUCTO}** · plan estándar de **{sava.EMPRESA}**: las mismas funciones para todos, con el color y el "
            "logo de su negocio.  \n"
            "Incluye: venta con lector de código de barras, inventario con alertas de stock mínimo y pedido "
            "sugerido, historial y anulación de ventas, cuadre de caja, reportes con informe en PDF y un acceso "
            "con clave.  \n"
            + ("" if cliente else "¿Necesita campos a la medida, centro de inventario o resumen con IA? Eso es **SAVA Stock**. "
               "Vea los planes en **Conozca SAVA**.  \n")
            + sava.NOTA_DIAN
        )
        boton_whatsapp(f"Soporte por WhatsApp · {sava.TELEFONO}",
                       sava.enlace_soporte(ctx.cfg.get("negocio.nombre", ""), "Ajustes"))


def tiene_datos_reales(ctx: Ctx) -> bool:
    return not ctx.es_demo and not ctx.store.tabla(schema.VENTAS).empty


def _empezar_en_limpio(ctx: Ctx) -> None:
    st.divider()
    st.markdown("**Empezar con datos reales** borra ventas, movimientos y cierres de caja. "
                "Puede conservar el catálogo (queda con stock en cero) o borrarlo también.")
    conservar = st.toggle("Conservar el catálogo de productos", value=False)
    ok_real = st.checkbox("Entiendo que esto borra las ventas y el stock", key="ok_real")
    if tiene_datos_reales(ctx):  # con ventas de verdad no basta una casilla
        nombre = ctx.cfg.get("negocio.nombre", "")
        st.warning("Este negocio tiene ventas reales. Descargue primero el respaldo y escriba el nombre del negocio "
                   "para confirmar.", icon=":material/warning:")
        escrito = st.text_input(f"Escriba «{nombre}»", key="ok_nombre")
        ok_real = ok_real and escrito.strip().lower() == nombre.strip().lower()
    if st.button("Empezar con datos reales", type="primary", disabled=not ok_real):
        if ejecutar(lambda: demo.empezar_en_limpio(ctx.store, conservar) or True, "Listo para operar"):
            st.rerun()
