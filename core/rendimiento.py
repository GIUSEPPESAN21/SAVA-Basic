"""Rendimiento de un termo de esencia: cuántos frascos salen de cada presentación y cuánto deja cada uno.

Un termo grande (por ejemplo 440 ml) se reparte en frascos de distinto tamaño: 5 de 88 ml o 10 de 44 ml.
Todo el cálculo usa enteros (ml y pesos COP); nunca `float`. Sin Streamlit.
"""
from __future__ import annotations

from dataclasses import dataclass
from decimal import Decimal

from core.money import round_half_up_pesos

ML_TERMO_DEFECTO = 440
ML_MAXIMO = 100_000
MERMA_MAXIMA_PCT = 30
NOMBRE_MAXIMO = 60


class RendimientoError(ValueError):
    """Dato inválido del cálculo (mensaje listo para mostrar)."""


@dataclass(frozen=True)
class Presentacion:
    nombre: str
    ml: int
    precio_venta: int = 0
    costo_envase: int = 0  # frasco, tapa, etiqueta y caja por unidad

    def __post_init__(self) -> None:
        if not self.nombre.strip():
            raise RendimientoError("Cada presentación necesita un nombre.")
        if len(self.nombre) > NOMBRE_MAXIMO:
            raise RendimientoError(f"El nombre «{self.nombre[:20]}…» es muy largo (máximo {NOMBRE_MAXIMO}).")
        if not 0 < self.ml <= ML_MAXIMO:
            raise RendimientoError(f"{self.nombre}: los ml por frasco deben ser mayores que cero.")
        if self.precio_venta < 0 or self.costo_envase < 0:
            raise RendimientoError(f"{self.nombre}: el precio y el envase no pueden ser negativos.")


@dataclass(frozen=True)
class Linea:
    """Resultado de una presentación dentro de un termo."""

    presentacion: Presentacion
    frascos: int
    ml_usados: int
    costo_frasco: int  # esencia + envase
    utilidad_frasco: int
    ingreso: int
    utilidad: int


@dataclass(frozen=True)
class Resultado:
    ml_termo: int
    ml_utiles: int  # lo que realmente se puede repartir (termo menos merma)
    merma_ml: int
    ml_usados: int
    ml_sobrante: int  # útil que no alcanza para otro frasco (o que falta si es negativo)
    alcanza: bool
    lineas: list[Linea]
    ingreso: int
    utilidad: int


def _validar_termo(ml_termo: int, costo_termo: int, merma_pct: int) -> None:
    if not 0 < ml_termo <= ML_MAXIMO:
        raise RendimientoError("Los ml del termo deben ser mayores que cero.")
    if costo_termo < 0:
        raise RendimientoError("El costo del termo no puede ser negativo.")
    if not 0 <= merma_pct <= MERMA_MAXIMA_PCT:
        raise RendimientoError(f"La merma debe estar entre 0 % y {MERMA_MAXIMA_PCT} %.")


def ml_utiles(ml_termo: int, merma_pct: int = 0) -> int:
    """ml que se pueden repartir. La merma (lo que queda pegado o se derrama) se redondea hacia abajo."""
    _validar_termo(ml_termo, 0, merma_pct)
    return ml_termo * (100 - merma_pct) // 100


def cuantos_caben(ml_termo: int, ml_frasco: int, merma_pct: int = 0) -> tuple[int, int]:
    """(frascos completos, ml que sobran) si todo el termo se envasa en un solo tamaño."""
    if ml_frasco <= 0:
        raise RendimientoError("Los ml por frasco deben ser mayores que cero.")
    util = ml_utiles(ml_termo, merma_pct)
    return util // ml_frasco, util % ml_frasco


def analizar(
    ml_termo: int,
    costo_termo: int,
    cantidades: list[tuple[Presentacion, int]],
    merma_pct: int = 0,
) -> Resultado:
    """Reparte un termo en la mezcla pedida. El costo del termo se divide por ml realmente envasados,
    así el sobrante no se regala: lo pagan los frascos que sí salieron."""
    _validar_termo(ml_termo, costo_termo, merma_pct)
    util = ml_utiles(ml_termo, merma_pct)
    if any(n < 0 for _, n in cantidades):
        raise RendimientoError("Las cantidades de frascos no pueden ser negativas.")
    usados = sum(p.ml * n for p, n in cantidades)
    lineas: list[Linea] = []
    for p, n in cantidades:
        esencia = round_half_up_pesos(Decimal(costo_termo) * p.ml / Decimal(usados)) if usados else 0
        costo_frasco = esencia + p.costo_envase
        utilidad_frasco = p.precio_venta - costo_frasco if p.precio_venta else 0
        lineas.append(
            Linea(p, n, p.ml * n, costo_frasco, utilidad_frasco, p.precio_venta * n, utilidad_frasco * n)
        )
    return Resultado(
        ml_termo=ml_termo,
        ml_utiles=util,
        merma_ml=ml_termo - util,
        ml_usados=usados,
        ml_sobrante=util - usados,
        alcanza=usados <= util,
        lineas=lineas,
        ingreso=sum(x.ingreso for x in lineas),
        utilidad=sum(x.utilidad for x in lineas),
    )


def rendimiento_por_presentacion(
    ml_termo: int, costo_termo: int, presentaciones: list[Presentacion], merma_pct: int = 0
) -> list[Resultado]:
    """Un resultado por presentación, envasando todo el termo en ese solo tamaño."""
    salida = []
    for p in presentaciones:
        frascos, _ = cuantos_caben(ml_termo, p.ml, merma_pct)
        salida.append(analizar(ml_termo, costo_termo, [(p, frascos)], merma_pct))
    return salida
