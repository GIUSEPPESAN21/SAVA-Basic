"""Datos de demostración: catálogo base con stock y 30 días de ventas simuladas.

Hay dos perfiles: `general` (miscelánea, la demo pública de SAVA Basic) y `perfumeria` («Perfumes Demo»).
Todo lo que genera este módulo es FICTICIO (catálogos de ejemplo, nombres inventados, ventas simuladas). Sirve
para mostrar el programa funcionando al cliente; antes de empezar a operar se borra con «Empezar con datos
reales».
"""
from __future__ import annotations

import random
from dataclasses import dataclass
from datetime import date, datetime, timedelta
from pathlib import Path

import pandas as pd

from core import sava, schema
from core.catalogo import costo_estimado, ean13_interno, leer_catalogo_demo
from core.inventario import PREFIJO_SKU, etiqueta
from core.storage import Store, tablas_vacias
from core.timeutil import BOGOTA, UTC, local_date, now_utc, to_iso_utc


@dataclass(frozen=True)
class Perfil:
    """Qué tipo de negocio simula la demo: catálogo, ritmo de ventas y datos del negocio."""

    nombre: str
    catalogo: Path
    config: dict[str, str]
    peso_categoria: dict[str, int]
    margen_categoria: dict[str, int]
    margen_defecto: int
    peso_hora: dict[int, int]
    ventas_dia: dict[int, int]  # lunes=0 ... domingo=6
    medios: list[tuple[str, int]]
    lineas_por_venta: tuple[list[int], list[int]]  # (cantidad de líneas, pesos)
    cantidades: dict[str, list[int]]  # cantidades posibles por categoría
    cantidades_defecto: list[int]


_RAIZ = Path(__file__).resolve().parent.parent / "data"
_MENSAJE = "¡Gracias por su compra! Recibo de demostración de SAVA Basic."

PERFIL_GENERAL = "general"
PERFIL_PERFUMERIA = "perfumeria"
PERFILES: dict[str, Perfil] = {
    # Miscelánea típica (la demo pública de SAVA Basic).
    PERFIL_GENERAL: Perfil(
        nombre=PERFIL_GENERAL,
        catalogo=_RAIZ / "catalogo_demo.csv",
        config={"negocio.nombre": "Tienda demo · SAVA Basic", "negocio.ciudad": "Buga, Valle del Cauca",
                "negocio.whatsapp": sava.WHATSAPP, "recibo.mensaje": _MENSAJE},
        peso_categoria={"Alimentos": 34, "Bebidas": 26, "Aseo y hogar": 12, "Cuidado personal": 9, "Papelería": 8,
                        "Otros": 7, "Tecnología": 2},
        margen_categoria={"Tecnología": 30},
        margen_defecto=24,
        # Picos en la mañana y al final de la tarde; sábado y domingo son los días fuertes.
        peso_hora={7: 3, 8: 5, 9: 5, 10: 4, 11: 4, 12: 5, 13: 4, 14: 3, 15: 3, 16: 4, 17: 6, 18: 7, 19: 5, 20: 2},
        ventas_dia={0: 22, 1: 20, 2: 20, 3: 22, 4: 26, 5: 32, 6: 28},
        medios=[("Efectivo", 60), ("Nequi", 20), ("Daviplata", 6), ("Transferencia", 6), ("Datáfono", 8)],
        lineas_por_venta=([1, 2, 3, 4], [40, 35, 18, 7]),
        cantidades={"Alimentos": [1, 1, 1, 2, 2, 3]},
        cantidades_defecto=[1, 1, 1, 2],
    ),
    # Perfumería: pocas ventas de ticket alto, más datáfono y transferencias, viernes y sábado fuertes.
    PERFIL_PERFUMERIA: Perfil(
        nombre=PERFIL_PERFUMERIA,
        catalogo=_RAIZ / "catalogo_perfumeria.csv",
        config={"negocio.nombre": "Perfumes Demo", "negocio.ciudad": "Buga, Valle del Cauca",
                "negocio.whatsapp": sava.WHATSAPP, "recibo.mensaje": _MENSAJE},
        # Las lociones preparadas en casa dejan más que el perfume de marca.
        peso_categoria={"Lociones de la casa": 30, "Perfumes mujer": 20, "Perfumes hombre": 16, "Unisex": 8,
                        "Cuerpo y hogar": 12, "Estuches y regalos": 9, "Accesorios": 5},
        margen_categoria={"Lociones de la casa": 60, "Accesorios": 55, "Cuerpo y hogar": 50},
        margen_defecto=42,
        peso_hora={9: 3, 10: 4, 11: 5, 12: 6, 13: 4, 14: 4, 15: 5, 16: 6, 17: 8, 18: 8, 19: 5, 20: 2},
        ventas_dia={0: 7, 1: 7, 2: 8, 3: 8, 4: 13, 5: 17, 6: 11},
        medios=[("Efectivo", 35), ("Nequi", 22), ("Daviplata", 5), ("Transferencia", 13), ("Datáfono", 25)],
        lineas_por_venta=([1, 2, 3], [60, 32, 8]),
        cantidades={},
        cantidades_defecto=[1, 1, 1, 1, 2],
    ),
}


def perfil_de(nombre: str | None) -> Perfil:
    """Perfil por nombre; cualquier valor desconocido cae en la demo general."""
    return PERFILES.get((nombre or "").strip().lower(), PERFILES[PERFIL_GENERAL])


def construir(
    ahora: datetime | None = None, dias: int = 30, semilla: int = 7, perfil: str | None = None
) -> dict[str, pd.DataFrame]:
    pf = perfil_de(perfil)
    ahora = ahora or now_utc()
    rnd = random.Random(semilla)
    cat = leer_catalogo_demo(pf.catalogo)
    hoy = local_date(ahora)
    inicio_local = datetime(hoy.year, hoy.month, hoy.day, 6, 30, tzinfo=BOGOTA) - timedelta(days=dias)
    creado = to_iso_utc(inicio_local.astimezone(UTC))

    productos, movs, ventas, items = [], [], [], []
    stock: dict[str, int] = {}
    info: dict[str, dict] = {}
    for k, r in enumerate(cat.to_dict("records"), start=1):
        sku = f"{PREFIJO_SKU}{k:04d}"
        precio = int(r["precio_ejemplo"])
        upp = int(r["unidades_paquete"])
        prod = {
            "sku": sku,
            "codigo_barras": ean13_interno(k),
            "nombre": r["nombre"],
            "categoria": r["categoria"],
            "presentacion": r["presentacion"],
            "precio_venta": precio,
            "costo": costo_estimado(precio, pf.margen_categoria.get(r["categoria"], pf.margen_defecto)),
            "stock_minimo": int(r["stock_minimo"]),
            "unidades_paquete": upp,
            "precio_paquete": int(r["precio_paquete_ejemplo"]),
            "activo": 1,
            "creado_utc": creado,
        }
        productos.append(prod)
        info[sku] = prod
        inicial = int(r["stock_minimo"]) * rnd.choice([3, 4, 5]) + rnd.randint(0, 6)
        stock[sku] = inicial
        movs.append(_mov(len(movs) + 1, inicio_local, sku, "inicial", inicial, prod["costo"], "", "Stock inicial (demo)"))

    por_cat: dict[str, list[str]] = {}
    for sku, p in info.items():
        por_cat.setdefault(p["categoria"], []).append(sku)
    cats = list(por_cat)
    pesos_cat = [pf.peso_categoria.get(c, 1) for c in cats]
    horas = list(pf.peso_hora)
    pesos_h = list(pf.peso_hora.values())

    venta_id = 0
    for d in range(dias, -1, -1):
        dia = inicio_local + timedelta(days=dias - d)
        if d == 0:
            limite_hora = ahora.astimezone(BOGOTA).hour
        else:
            limite_hora = 24
        # Reposición los lunes y jueves: lo que esté bajo el mínimo se repone.
        if dia.weekday() in (0, 3) and d > 0:
            t = dia.replace(hour=6, minute=45)
            for sku, p in info.items():
                # Algunos productos no se reponen la última semana: así el demo muestra alertas reales.
                if d <= 8 and int(sku[-4:]) % 6 == 4:
                    continue
                if stock[sku] <= p["stock_minimo"] * 2:
                    cant = p["stock_minimo"] * 3
                    stock[sku] += cant
                    movs.append(_mov(len(movs) + 1, t, sku, "entrada", cant, p["costo"], "", "Pedido al proveedor (demo)"))
        n = int(pf.ventas_dia[dia.weekday()] * rnd.uniform(0.8, 1.2))
        momentos = sorted(
            dia.replace(hour=rnd.choices(horas, pesos_h)[0], minute=rnd.randint(0, 59), second=rnd.randint(0, 59))
            for _ in range(n)
        )
        for t in momentos:
            if t.hour >= limite_hora or t.astimezone(UTC) > ahora:
                continue
            lineas = []
            usados: set[str] = set()
            for _ in range(rnd.choices(*pf.lineas_por_venta)[0]):
                opciones = por_cat[rnd.choices(cats, pesos_cat)[0]]
                # Rotación: los productos con stock mínimo alto son los que más salen.
                sku = rnd.choices(opciones, [info[s]["stock_minimo"] for s in opciones])[0]
                if sku in usados:
                    continue
                p = info[sku]
                if p["unidades_paquete"] > 1 and rnd.random() < 0.15:
                    modo, cant = "paquete", 1
                    unidades, precio = p["unidades_paquete"], p["precio_paquete"]
                else:
                    modo = "unidad"
                    cant = rnd.choice(pf.cantidades.get(p["categoria"], pf.cantidades_defecto))
                    unidades, precio = cant, p["precio_venta"]
                if unidades > stock[sku]:
                    continue
                stock[sku] -= unidades
                usados.add(sku)
                lineas.append((sku, modo, cant, unidades, precio))
            if not lineas:
                continue
            venta_id += 1
            subtotal = sum(c * pr for _, _, c, _, pr in lineas)
            descuento = (subtotal // 20 // 100) * 100 if subtotal >= 50000 and rnd.random() < 0.3 else 0
            total = subtotal - descuento
            medio = rnd.choices([m for m, _ in pf.medios], [w for _, w in pf.medios])[0]
            recibido = total
            if medio == "Efectivo":
                recibido = -(-total // 5000) * 5000 if rnd.random() < 0.7 else total
            costo_total = sum(info[s]["costo"] * u for s, _, _, u, _ in lineas)
            ventas.append(
                {
                    "id": venta_id,
                    "fecha_utc": to_iso_utc(t.astimezone(UTC)),
                    "fecha_local": t.date().isoformat(),
                    "hora_local": t.strftime("%H:%M"),
                    "subtotal": subtotal,
                    "descuento": descuento,
                    "total": total,
                    "costo_total": costo_total,
                    "medio_pago": medio,
                    "recibido": recibido,
                    "cambio": recibido - total,
                    "estado": "activa",
                    "motivo_anulacion": "",
                    "nota": "",
                }
            )
            for sku, modo, cant, unidades, precio in lineas:
                p = info[sku]
                items.append(
                    {
                        "venta_id": venta_id,
                        "sku": sku,
                        "nombre": etiqueta(p["nombre"], p["presentacion"]),
                        "modo": modo,
                        "cantidad": cant,
                        "unidades": unidades,
                        "precio_unitario": precio,
                        "total_linea": cant * precio,
                        "costo_linea": p["costo"] * unidades,
                    }
                )
                movs.append(_mov(len(movs) + 1, t, sku, "venta", -unidades, p["costo"], f"V-{venta_id}", ""))

    tablas = tablas_vacias()
    tablas[schema.PRODUCTOS] = pd.DataFrame(productos, columns=schema.columnas(schema.PRODUCTOS))
    tablas[schema.MOVIMIENTOS] = pd.DataFrame(movs, columns=schema.columnas(schema.MOVIMIENTOS))
    tablas[schema.VENTAS] = pd.DataFrame(ventas, columns=schema.columnas(schema.VENTAS))
    tablas[schema.VENTA_ITEMS] = pd.DataFrame(items, columns=schema.columnas(schema.VENTA_ITEMS))
    tablas[schema.CONFIG] = pd.DataFrame(
        [{"clave": "demo.activo", "valor": "si"}, {"clave": "demo.fecha", "valor": hoy.isoformat()}]
    )
    return tablas


# Datos del negocio de la demostración: la demo es de SAVA, para mostrarla a posibles clientes.
# Cada perfil trae los suyos en `PERFILES[...].config`.
_CLAVES_DEMO = {"demo.activo", "demo.fecha"}


def necesita_renovar(cfg: dict[str, str], hoy: date) -> bool:
    """La demo pública se regenera una vez al día para que «Hoy» siempre tenga ventas."""
    return cfg.get("demo.activo") == "si" and cfg.get("demo.fecha", "") != hoy.isoformat()


def _mov(i: int, t_local: datetime, sku: str, tipo: str, cant: int, costo: int, ref: str, nota: str) -> dict:
    return {
        "id": i,
        "fecha_utc": to_iso_utc(t_local.astimezone(UTC)),
        "fecha_local": t_local.date().isoformat(),
        "sku": sku,
        "tipo": tipo,
        "cantidad": cant,
        "costo_unitario": costo,
        "referencia": ref,
        "nota": nota,
    }


def cargar_demo(store: Store, ahora: datetime | None = None, perfil: str | None = None) -> None:
    """Reemplaza TODA la base por los datos de demostración del perfil (por defecto, la demo general)."""
    pf = perfil_de(perfil)
    nuevas = construir(ahora, perfil=perfil)
    with store.transaction("Carga datos de demostración") as tx:
        for nombre, df in nuevas.items():
            if nombre == schema.CONFIG:
                cfg = tx.tabla(schema.CONFIG)
                actuales = set(cfg["clave"])
                propias = [{"clave": k, "valor": v} for k, v in pf.config.items() if k not in actuales]
                cfg = cfg[~cfg["clave"].isin(_CLAVES_DEMO)]
                df = pd.concat([cfg, df, pd.DataFrame(propias, columns=["clave", "valor"])], ignore_index=True)
            tx.reemplazar(nombre, df)


def empezar_en_limpio(store: Store, conservar_productos: bool = True) -> None:
    """Borra ventas, movimientos y cierres del demo. Puede conservar el catálogo (con stock en cero)."""
    with store.transaction("Empieza con datos reales") as tx:
        for nombre in (schema.MOVIMIENTOS, schema.VENTAS, schema.VENTA_ITEMS, schema.CIERRES_CAJA):
            tx.reemplazar(nombre, pd.DataFrame(columns=schema.columnas(nombre)))
        if not conservar_productos:
            tx.reemplazar(schema.PRODUCTOS, pd.DataFrame(columns=schema.columnas(schema.PRODUCTOS)))
        cfg = tx.tabla(schema.CONFIG)
        tx.reemplazar(schema.CONFIG, cfg[~cfg["clave"].isin(_CLAVES_DEMO)])
