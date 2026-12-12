"""Reportes, gráficos, resumen automático e informe en PDF."""
from __future__ import annotations

from datetime import date, timedelta

import plotly.express as px
import streamlit as st

from core import analisis, reporte_pdf, schema
from core.timeutil import hora_colombiana, local_date, now_utc
from views.contexto import Ctx, con_pesos, cop, pedido
from views.ui import encabezado, vitrina_stock

_AZUL = "#2563EB"
_CFG = {"displayModeBar": False}


def _rango(hoy: date) -> tuple[date, date] | None:
    opciones = ["Hoy", "Últimos 7 días", "Este mes", "Últimos 30 días", "Personalizado"]
    elegido = st.segmented_control("Periodo", opciones, default="Últimos 7 días")
    if elegido == "Hoy":
        return hoy, hoy
    if elegido == "Este mes":
        return hoy.replace(day=1), hoy
    if elegido == "Últimos 30 días":
        return hoy - timedelta(days=29), hoy
    if elegido == "Personalizado":
        r = st.date_input("Fechas", value=(hoy - timedelta(days=13), hoy), max_value=hoy, format="DD/MM/YYYY")
        return tuple(r) if isinstance(r, tuple) and len(r) == 2 else None
    return hoy - timedelta(days=6), hoy


def _barras(df, x, y, titulo, horizontal=False):
    fig = px.bar(df, x=y if horizontal else x, y=x if horizontal else y, orientation="h" if horizontal else "v",
                 title=titulo, color_discrete_sequence=[_AZUL])
    fig.update_layout(margin=dict(l=10, r=10, t=52, b=10), height=360, font=dict(size=15, family="Inter", color="#0F172A"),
                      xaxis_title=None, yaxis_title=None, separators=",.", paper_bgcolor="#FFFFFF",
                      plot_bgcolor="#FFFFFF", bargap=.28, title=dict(font=dict(size=18, weight=700), x=.02),
                      hoverlabel=dict(bgcolor="#0F172A", font=dict(color="#FFFFFF", family="Inter")))
    fig.update_xaxes(gridcolor="#EEF2F7", zeroline=False)
    fig.update_yaxes(gridcolor="#EEF2F7", zeroline=False)
    fig.update_traces(marker_cornerradius=6)
    eje = fig.update_xaxes if horizontal else fig.update_yaxes
    eje(tickprefix="$ ", tickformat=",d")
    fig.update_traces(hovertemplate="%{y}: $ %{x:,d}<extra></extra>" if horizontal
                      else "%{x}: $ %{y:,d}<extra></extra>")
    if horizontal:
        fig.update_yaxes(autorange="reversed")
    return fig


def render(ctx: Ctx) -> None:
    encabezado("Reportes", "Cómo va el negocio, en números y en palabras")
    ahora = now_utc()
    hoy = local_date(ahora)
    rango = _rango(hoy)
    if not rango:
        st.info("Elija la fecha final.")
        return
    desde, hasta = rango
    productos = ctx.store.tabla(schema.PRODUCTOS)

    def calcular():
        v, i = analisis.filtrar(ctx.store.tabla(schema.VENTAS), ctx.store.tabla(schema.VENTA_ITEMS), desde, hasta)
        horas = analisis.por_hora(v)
        dias = analisis.por_dia(v)
        return {
            "k": analisis.kpis(v, i),
            "dias": dias.assign(fecha_local=dias["fecha_local"].map(lambda f: f"{f[8:10]}/{f[5:7]}")),
            "horas": horas,
            "cats": analisis.por_categoria(i, productos),
            "top": analisis.top_productos(i, 10),
            "medios": analisis.por_medio(v),
        }

    r = ctx.store.memo(f"reporte_{desde}_{hasta}", calcular)
    k = r["k"]
    c = st.columns([1.35, 1.35, 1, 1])
    c[0].metric("Ventas", cop(k.ventas), delta=f"{k.num_ventas} ventas · {k.unidades} unidades", delta_color="off",
                delta_arrow="off", border=True)
    c[1].metric("Utilidad bruta", cop(k.utilidad_bruta), delta=f"margen {k.margen}", delta_color="off",
                delta_arrow="off", border=True)
    c[2].metric("Ticket promedio", cop(k.ticket_promedio), border=True)
    c[3].metric("Descuentos dados", cop(k.descuentos), border=True)

    if k.num_ventas == 0:
        st.info("No hay ventas en este periodo.")
        return

    dias, horas, cats, top, medios = r["dias"], r["horas"], r["cats"], r["top"], r["medios"]
    g1, g2 = st.columns(2)
    if len(dias) > 1:
        g1.plotly_chart(_barras(dias, "fecha_local", "ventas", "Ventas por día"), width="stretch", config=_CFG)
    else:
        g1.plotly_chart(_barras(medios, "medio_pago", "ventas", "Ventas por medio de pago"), width="stretch", config=_CFG)
    horas_txt = horas.assign(hora=horas["hora"].map(lambda h: f"{h:02d}:00"))
    g2.plotly_chart(_barras(horas_txt, "hora", "ventas", "¿A qué hora se vende más?"), width="stretch", config=_CFG)
    g3, g4 = st.columns(2)
    g3.plotly_chart(_barras(cats, "categoria", "ventas", "Ventas por categoría", horizontal=True), width="stretch", config=_CFG)
    g4.plotly_chart(_barras(top, "nombre", "ventas", "Productos más vendidos", horizontal=True), width="stretch", config=_CFG)

    st.subheader("Productos más vendidos", anchor=False)
    st.dataframe(con_pesos(top, "ventas", "utilidad"), hide_index=True, width="stretch",
                 column_config={"sku": "Código", "nombre": "Producto", "unidades": "Unidades", "ventas": "Ventas",
                                "utilidad": "Utilidad"})

    ped = pedido(ctx)
    resumen = analisis.resumen_local(k, top, horas, ped, desde, hasta)

    st.subheader("Resumen del periodo", anchor=False)
    with st.container(border=True):
        st.markdown(resumen)

    negocio = ctx.cfg.get("negocio.nombre") or "Mi negocio"
    st.download_button(
        "Descargar informe en PDF",
        lambda: reporte_pdf.generar(negocio, desde, hasta, k, top, cats, medios, ped, resumen,
                                    hora_colombiana(ahora)),
        f"informe_{desde}_{hasta}.pdf",
        mime="application/pdf",
        type="primary",
        icon=":material/picture_as_pdf:",
    )
    st.write("")
    vitrina_stock(negocio, "¿Quiere más análisis?")
