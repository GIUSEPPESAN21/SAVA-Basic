"""Plantilla de carga masiva y catálogo de demostración.

SAVA Basic no trae un catálogo a la medida del negocio: el propio negocio
llena la plantilla de Excel con sus productos y la sube.

`data/catalogo_demo.csv` es un catálogo GENÉRICO de miscelánea con
precios DE EJEMPLO, solo para el modo demostración. No son precios de
ningún negocio real.
"""
from __future__ import annotations

import io
from pathlib import Path

import pandas as pd

from core import kilo
from core.money import parse_pesos, round_half_up_pesos

RUTA_CATALOGO_DEMO = Path(__file__).resolve().parent.parent / "data" / "catalogo_demo.csv"

COLUMNAS_CARGA = [
    "categoria",
    "nombre",
    "presentacion",
    "unidades_paquete",
    "precio_venta",
    "precio_paquete",
    "costo",
    "stock_minimo",
    "stock_inicial",
    "codigo_barras",
    "unidad_venta",
]
# `unidad_venta` es opcional al cargar: las plantillas viejas (sin esa columna) se siguen cargando y todo queda
# «por unidad». «kg» = se vende por kilo: precio y costo por kilo, stock mínimo y stock inicial en GRAMOS.
COLUMNA_UNIDAD = "unidad_venta"

# Filas de ejemplo de la plantilla: se ignoran al cargar.
PREFIJO_EJEMPLO = "EJEMPLO"

_EJEMPLOS = [
    {
        "categoria": "Alimentos",
        "nombre": f"{PREFIJO_EJEMPLO} Arroz blanco",
        "presentacion": "Bolsa 500 g",
        "unidades_paquete": 1,
        "precio_venta": 2600,
        "precio_paquete": 0,
        "costo": 2000,
        "stock_minimo": 10,
        "stock_inicial": 40,
        "codigo_barras": "",
        "unidad_venta": "unidad",
    },
    {
        "categoria": "Bebidas",
        "nombre": f"{PREFIJO_EJEMPLO} Agua sin gas (se vende sola o en paca de 24)",
        "presentacion": "Botella 600 ml",
        "unidades_paquete": 24,
        "precio_venta": 1800,
        "precio_paquete": 38000,
        "costo": 1100,
        "stock_minimo": 24,
        "stock_inicial": 48,
        "codigo_barras": "",
        "unidad_venta": "unidad",
    },
]

INSTRUCCIONES = [
    ("categoria", "Grupo del producto (Alimentos, Aseo, Papelería…). Puede escribir la suya."),
    ("nombre", "Obligatorio. Nombre del producto. Las filas que empiezan por EJEMPLO se ignoran."),
    ("presentacion", "Tamaño o presentación: Bolsa 500 g, Talla M, Unidad…"),
    ("unidades_paquete", "1 si solo se vende por unidad. Si también se vende por caja o paca, cuántas unidades trae."),
    ("precio_venta", "Obligatorio. Precio por unidad en pesos, sin puntos ni decimales: 2600."),
    ("precio_paquete", "Solo si unidades_paquete es mayor que 1: precio del paquete completo."),
    ("costo", "Lo que le cuesta cada unidad al negocio (para calcular la utilidad)."),
    ("stock_minimo", "Cuando el stock llegue a este número, el programa avisa que hay que pedir."),
    ("stock_inicial", "Cuántas unidades hay hoy en el local."),
    ("codigo_barras", "Opcional. Escanéelo o escríbalo para vender con lector."),
    ("unidad_venta", "unidad (lo normal) o kg si se vende por peso: precio y costo POR KILO; stock en GRAMOS."),
]


def leer_catalogo_demo(ruta: Path = RUTA_CATALOGO_DEMO) -> pd.DataFrame:
    return pd.read_csv(ruta, dtype=str, keep_default_na=False)


def ean13_interno(n: int) -> str:
    """EAN-13 de uso interno (prefijo GS1 20-29 reservado para la tienda), con dígito de control."""
    base = f"20{n:010d}"
    suma = sum(int(d) * (3 if i % 2 else 1) for i, d in enumerate(base))
    return base + str((10 - suma % 10) % 10)


def costo_estimado(precio: int, margen_pct: int = 25) -> int:
    """Costo de ejemplo para el demo: precio menos el margen, redondeado a la decena."""
    bruto = precio * (100 - margen_pct) / 100
    return round_half_up_pesos(bruto / 10) * 10


def plantilla_carga() -> pd.DataFrame:
    """Plantilla vacía (con dos filas de ejemplo) para que el negocio llene sus productos."""
    return pd.DataFrame(_EJEMPLOS, columns=COLUMNAS_CARGA)


def plantilla_excel() -> bytes:
    """Libro con la hoja `productos` para llenar y la hoja `instrucciones`."""
    buf = io.BytesIO()
    with pd.ExcelWriter(buf, engine="openpyxl") as xw:
        plantilla_carga().to_excel(xw, sheet_name="productos", index=False)
        pd.DataFrame(INSTRUCCIONES, columns=["columna", "qué escribir"]).to_excel(
            xw, sheet_name="instrucciones", index=False
        )
    return buf.getvalue()


def validar_carga(df: pd.DataFrame) -> tuple[list[dict], list[str]]:
    """Valida una plantilla llenada. Devuelve (filas válidas, errores por fila)."""
    faltan = [c for c in COLUMNAS_CARGA if c not in df.columns and c != COLUMNA_UNIDAD]
    if faltan:
        return [], [f"Faltan columnas: {', '.join(faltan)}"]
    filas, errores = [], []
    for k, r in enumerate(df.fillna("").to_dict("records"), start=2):
        nombre = str(r["nombre"]).strip()
        if not nombre or nombre.upper().startswith(PREFIJO_EJEMPLO):
            continue
        try:
            fila = {
                "categoria": str(r["categoria"]).strip() or "General",
                "nombre": nombre,
                "presentacion": str(r["presentacion"]).strip(),
                "unidades_paquete": max(int(parse_pesos(r["unidades_paquete"] or 1)), 1),
                "precio_venta": parse_pesos(r["precio_venta"] or 0),
                "precio_paquete": parse_pesos(r["precio_paquete"] or 0),
                "costo": parse_pesos(r["costo"] or 0),
                "stock_minimo": parse_pesos(r["stock_minimo"] or 0),
                "stock_inicial": parse_pesos(r["stock_inicial"] or 0),
                "codigo_barras": str(r["codigo_barras"]).strip().removesuffix(".0"),
                "unidad_venta": kilo.unidad_valida(r.get(COLUMNA_UNIDAD, "")),
            }
        except ValueError as exc:
            errores.append(f"Fila {k} ({nombre}): {exc}")
            continue
        if fila["precio_venta"] <= 0:
            errores.append(f"Fila {k} ({nombre}): falta el precio de venta.")
            continue
        if fila["unidad_venta"] == kilo.KG and fila["unidades_paquete"] > 1:
            errores.append(f"Fila {k} ({nombre}): un producto por kilo no se vende por paquete.")
            continue
        if fila["unidades_paquete"] > 1 and fila["precio_paquete"] <= 0:
            errores.append(f"Fila {k} ({nombre}): falta el precio del paquete.")
            continue
        if min(fila["costo"], fila["stock_minimo"], fila["stock_inicial"], fila["precio_paquete"]) < 0:
            errores.append(f"Fila {k} ({nombre}): hay valores negativos.")
            continue
        filas.append(fila)
    return filas, errores
