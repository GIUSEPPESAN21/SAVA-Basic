"""Indicadores de ventas e inventario y resumen en palabras."""
from __future__ import annotations

from dataclasses import dataclass
from datetime import date

import pandas as pd

from core import kilo
from core.money import format_cop, format_percent


@dataclass
class Kpis:
    ventas: int
    num_ventas: int
    ticket_promedio: int
    utilidad_bruta: int
    descuentos: int
    unidades: int

    @property
    def margen(self) -> str:
        return format_percent(self.utilidad_bruta, self.ventas)


def filtrar(ventas: pd.DataFrame, items: pd.DataFrame, desde: date, hasta: date) -> tuple[pd.DataFrame, pd.DataFrame]:
    """Ventas activas con fecha local entre `desde` y `hasta` (inclusive) y sus ítems."""
    v = ventas[
        (ventas["estado"] == "activa")
        & (ventas["fecha_local"] >= desde.isoformat())
        & (ventas["fecha_local"] <= hasta.isoformat())
    ]
    i = items[items["venta_id"].isin(v["id"])]
    return v, i


def unidades_contables(i: pd.DataFrame) -> pd.Series:
    """Unidades de cada renglón para los totales: una venta por kilo cuenta como 1 (sus gramos no son unidades)."""
    if i.empty:
        return pd.Series(dtype="int64")
    return i["unidades"].where(i["modo"] != kilo.KG, 1).astype("int64")


def kpis(v: pd.DataFrame, i: pd.DataFrame) -> Kpis:
    total = int(v["total"].sum())
    n = len(v)
    return Kpis(
        ventas=total,
        num_ventas=n,
        ticket_promedio=total // n if n else 0,
        utilidad_bruta=total - int(v["costo_total"].sum()),
        descuentos=int(v["descuento"].sum()),
        unidades=int(unidades_contables(i).sum()),
    )


def por_dia(v: pd.DataFrame) -> pd.DataFrame:
    return v.groupby("fecha_local", as_index=False).agg(ventas=("total", "sum"), num=("id", "count"))


def por_hora(v: pd.DataFrame) -> pd.DataFrame:
    if v.empty:
        return pd.DataFrame(columns=["hora", "ventas", "num"])
    h = v.assign(hora=v["hora_local"].str[:2].astype(int))
    return h.groupby("hora", as_index=False).agg(ventas=("total", "sum"), num=("id", "count"))


def por_medio(v: pd.DataFrame) -> pd.DataFrame:
    return v.groupby("medio_pago", as_index=False).agg(ventas=("total", "sum"), num=("id", "count"))


def top_productos(i: pd.DataFrame, n: int = 10) -> pd.DataFrame:
    if i.empty:
        return pd.DataFrame(columns=["sku", "nombre", "unidades", "ventas", "utilidad", "por_kilo"])
    # En los productos por kilo `unidades` son gramos; `por_kilo` le dice a la pantalla cómo mostrarlos.
    g = i.assign(por_kilo=i["modo"] == kilo.KG).groupby(["sku", "nombre"], as_index=False).agg(
        unidades=("unidades", "sum"), ventas=("total_linea", "sum"), costo=("costo_linea", "sum"),
        por_kilo=("por_kilo", "any"),
    )
    g["utilidad"] = g["ventas"] - g["costo"]
    return g.drop(columns="costo").sort_values("ventas", ascending=False).head(n).reset_index(drop=True)


def por_categoria(i: pd.DataFrame, productos: pd.DataFrame) -> pd.DataFrame:
    if i.empty:
        return pd.DataFrame(columns=["categoria", "ventas", "unidades"])
    m = i.assign(unidades=unidades_contables(i)).merge(productos[["sku", "categoria"]], on="sku", how="left")
    m["categoria"] = m["categoria"].replace("", "Otros").fillna("Otros")
    return (
        m.groupby("categoria", as_index=False)
        .agg(ventas=("total_linea", "sum"), unidades=("unidades", "sum"))
        .sort_values("ventas", ascending=False)
        .reset_index(drop=True)
    )


def resumen_local(
    k: Kpis,
    top: pd.DataFrame,
    horas: pd.DataFrame,
    pedido: pd.DataFrame,
    desde: date,
    hasta: date,
) -> str:
    """Resumen automático en palabras, calculado aquí: siempre disponible y nunca inventa cifras."""
    if k.num_ventas == 0:
        return f"Entre el {desde:%d/%m} y el {hasta:%d/%m} no hay ventas registradas."
    lineas = [
        f"Entre el {desde:%d/%m} y el {hasta:%d/%m} se vendieron {format_cop(k.ventas)} en {k.num_ventas} ventas "
        f"(ticket promedio {format_cop(k.ticket_promedio)}). La utilidad bruta fue {format_cop(k.utilidad_bruta)}, "
        f"un margen de {k.margen}."
    ]
    if not top.empty:
        t = top.iloc[0]
        cuanto = kilo.formato_peso(t["unidades"]) if bool(t.get("por_kilo", False)) else f"{int(t['unidades'])} unidades"
        lineas.append(f"El producto que más vendió fue {t['nombre']}: {cuanto}, "
                      f"{format_cop(int(t['ventas']))}.")
    if not horas.empty:
        h = horas.sort_values("ventas", ascending=False).iloc[0]
        lineas.append(f"La hora más fuerte fue de {int(h['hora']):02d}:00 a {int(h['hora']):02d}:59; "
                      "conviene tener caja con cambio y los productos más vendidos a la mano antes de esa hora.")
    if not pedido.empty:
        agotados = pedido[pedido["stock"] <= 0]
        nombres = ", ".join(pedido["nombre"].head(5))
        lineas.append(f"Hay {len(pedido)} productos para pedir ({len(agotados)} agotados). Los primeros: {nombres}.")
    else:
        lineas.append("Ningún producto está por debajo de su stock mínimo.")
    return " ".join(lineas)
